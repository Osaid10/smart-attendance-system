import ExcelJS from 'exceljs';
import { aiServiceClient, RecognitionResult } from '../../integrations/ai-service/ai-service.client';
import { logger } from '../../config/logger';
import { config } from '../../config';
import { prisma } from '../../config/database';
import { emailService } from '../email/email.service';

/**
 * Fire-and-forget: kick off recognition emails for every known student in the
 * result, without blocking the caller on SMTP latency. Returns a Promise that
 * resolves to the list of student IDs we actually emailed (so the HTTP
 * response can surface a visual confirmation on the tester dashboard).
 *
 * Safe to call when EMAIL_ENABLED=false — it short-circuits quietly.
 */
async function fireEmailsForResult(result: RecognitionResult, excelBuffer?: Buffer): Promise<string[]> {
  if (!emailService.isEnabled() || result.recognizedStudents.length === 0) {
    return [];
  }
  const recognisedAtText = new Date().toLocaleString('en-GB', {
    day: '2-digit', month: 'long', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  });
  const emailed: string[] = [];

  // Use Promise.all so parallel SMTP sends complete together, but each
  // individual send already swallows its own errors.
  await Promise.all(
    result.recognizedStudents.map(async (rec) => {
      try {
        const student = await prisma.student.findUnique({ where: { id: rec.studentId } });
        if (!student?.email) return;
        const ok = await emailService.sendRecognitionEmail({
          student: {
            id: student.id,
            firstName: student.firstName,
            lastName: student.lastName,
            email: student.email,
            registrationNumber: student.registrationNumber,
          },
          recognition: {
            confidence: rec.confidence,
            distance: rec.distance,
            matchMethod: rec.matchMethod,
          },
          annotatedImageBase64: result.annotatedImageBase64,
          excelBuffer,
          recognisedAtText,
        });
        if (ok) emailed.push(student.id);
      } catch (err) {
        const msg = err instanceof Error ? err.message : String(err);
        logger.warn(`fireEmailsForResult: ${msg}`);
      }
    }),
  );
  return emailed;
}

class TestingService {
  // ── Student pool filtering ────────────────────────────────────────────
  // 2022xxx and 2023xxx students are in separate classrooms and must NOT
  // be matched against each other. The tester selects a classYear on the
  // dashboard; this helper restricts the pool accordingly.

  private async getFilteredStudentIds(classYear?: string): Promise<string[]> {
    const all = await aiServiceClient.getAllStudentsWithMetadata();
    if (!classYear || classYear === 'all') {
      return all.map(s => s.studentId);
    }
    const filtered = all.filter(s => s.registrationNumber.startsWith(classYear));
    return filtered.map(s => s.studentId);
  }

  async cameraHealth() {
    return aiServiceClient.cameraHealth();
  }

  cameraStreamUrl(overlay: boolean = true): string {
    return aiServiceClient.cameraStreamUrl(overlay);
  }

  async recognizeFromCamera(threshold?: number, classYear?: string): Promise<RecognitionResult> {
    const studentIds = await this.getFilteredStudentIds(classYear);
    logger.info(`Testing camera recognize: ${studentIds.length} students (class=${classYear || 'all'})`);
    return aiServiceClient.recognizeFromCamera(studentIds, threshold || 1.1);
  }

  async startLiveDetection(threshold?: number, classYear?: string) {
    const studentIds = await this.getFilteredStudentIds(classYear);
    return aiServiceClient.startLiveDetection(studentIds, threshold || 1.1);
  }

  async stopLiveDetection() {
    return aiServiceClient.stopLiveDetection();
  }

  async setFlash(on: boolean) {
    return aiServiceClient.setCameraFlash(on);
  }
  async recognizeImages(
    imagePaths: string[],
    threshold?: number,
    classYear?: string,
  ): Promise<Array<{ filename: string; result: RecognitionResult }>> {
    const studentIds = await this.getFilteredStudentIds(classYear);
    logger.info(`Testing recognize: ${imagePaths.length} images, ${studentIds.length} students (class=${classYear || 'all'})`);

    const results: Array<{ filename: string; result: RecognitionResult }> = [];

    for (const imagePath of imagePaths) {
      const filename = imagePath.split(/[\\/]/).pop() || 'unknown';
      try {
        // Emails no longer auto-fire — the frontend triggers them via the
        // dedicated "Send Emails" button on each result card.
        const result = await aiServiceClient.recognizeFaces(
          imagePath,
          studentIds,
          threshold || 1.1
        );
        results.push({ filename, result });
      } catch (err: any) {
        logger.error(`Recognition failed for ${filename}:`, err?.message);
        results.push({
          filename,
          result: {
            facesDetected: 0,
            facesRecognized: 0,
            recognizedStudents: [],
            unknownFaces: [],
            processingTimeMs: 0,
          },
        });
      }
    }

    return results;
  }

  /**
   * Send recognition emails for an already-computed recognition result.
   * Invoked from the tester dashboard's "Send Emails" button, which passes
   * back the list of recognized students (and the annotated snapshot). We
   * defer SMTP until the user explicitly clicks so fast experimentation on
   * images doesn't burn through the 500/day Gmail quota.
   */
  async sendEmailsForResult(payload: {
    recognizedStudents: Array<{
      studentId: string;
      confidence: number;
      distance?: number;
      matchMethod?: string;
    }>;
    annotatedImageBase64?: string;
  }): Promise<{ emailsSent: string[]; skipped: Array<{ studentId: string; reason: string }> }> {
    if (!emailService.isEnabled()) {
      return {
        emailsSent: [],
        skipped: payload.recognizedStudents.map(r => ({
          studentId: r.studentId, reason: 'email_disabled',
        })),
      };
    }
    // Reuse the existing fire helper by projecting the click payload into a
    // RecognitionResult shape. We only populate the fields the helper reads.
    // Look up names/regNums for each student so we can build the Excel sheet
    const studentRows = await Promise.all(
      payload.recognizedStudents.map(async (r) => {
        const s = await prisma.student.findUnique({ where: { id: r.studentId } });
        return {
          studentId: r.studentId,
          registrationNumber: s?.registrationNumber || '',
          name: s ? `${s.firstName} ${s.lastName}`.trim() : '',
          confidence: r.confidence,
          distance: r.distance ?? 0,
          matchMethod: r.matchMethod,
          faceLocation: { x1: 0, y1: 0, x2: 0, y2: 0 },
        };
      }),
    );

    // Generate the Excel sheet (present students only, 2 columns) — built
    // once and attached to every email in the batch.
    let excelBuffer: Buffer | undefined;
    try {
      excelBuffer = await this.generateExcel(
        studentRows.map((s) => ({
          registrationNumber: s.registrationNumber,
          name: s.name,
          status: 'PRESENT',
        })),
        'Attendance',
      );
    } catch (err) {
      logger.warn(`Excel generation for email failed: ${err instanceof Error ? err.message : err}`);
    }

    const fakeResult: RecognitionResult = {
      facesDetected: payload.recognizedStudents.length,
      facesRecognized: payload.recognizedStudents.length,
      recognizedStudents: studentRows,
      unknownFaces: [],
      annotatedImageBase64: payload.annotatedImageBase64,
      processingTimeMs: 0,
    };
    const emailsSent = await fireEmailsForResult(fakeResult, excelBuffer);
    const emailedSet = new Set(emailsSent);
    const skipped = payload.recognizedStudents
      .filter(r => !emailedSet.has(r.studentId))
      .map(r => ({ studentId: r.studentId, reason: 'skipped_or_failed' }));
    return { emailsSent, skipped };
  }

  async getAllRegisteredStudents() {
    return aiServiceClient.getAllStudentsWithMetadata();
  }

  async generateExcel(
    recognizedStudents: Array<{
      registrationNumber: string;
      name: string;
      status: string;
      confidence?: number;
      distance?: number;
      matchMethod?: string;
    }>,
    title?: string
  ): Promise<Buffer> {
    const workbook = new ExcelJS.Workbook();
    const sheet = workbook.addWorksheet('Attendance');

    const heading = title || 'Attendance';
    const date = new Date().toLocaleDateString('en-GB');

    // Title row
    sheet.mergeCells('A1', 'B1');
    const titleCell = sheet.getCell('A1');
    titleCell.value = `${heading} (${date})`;
    titleCell.font = { bold: true, size: 14 };
    titleCell.alignment = { horizontal: 'center' };

    // Header row — only 2 columns
    const headerRow = sheet.addRow(['Registration No.', 'Student Name']);
    headerRow.eachCell((cell) => {
      cell.font = { bold: true, color: { argb: 'FFFFFFFF' } };
      cell.fill = { type: 'pattern', pattern: 'solid', fgColor: { argb: 'FF800020' } };
      cell.alignment = { horizontal: 'center' };
      cell.border = {
        top: { style: 'thin' }, bottom: { style: 'thin' },
        left: { style: 'thin' }, right: { style: 'thin' },
      };
    });

    // Present students only, sorted by reg number
    const present = [...recognizedStudents]
      .filter((s) => s.status === 'PRESENT')
      .sort((a, b) => a.registrationNumber.localeCompare(b.registrationNumber));

    present.forEach((student) => {
      const row = sheet.addRow([student.registrationNumber, student.name]);
      row.eachCell((cell) => {
        cell.border = {
          top: { style: 'thin' }, bottom: { style: 'thin' },
          left: { style: 'thin' }, right: { style: 'thin' },
        };
      });
      row.getCell(1).alignment = { horizontal: 'center' };
    });

    // Column widths
    sheet.getColumn(1).width = 22;
    sheet.getColumn(2).width = 35;

    // Summary
    sheet.addRow([]);
    const summaryRow = sheet.addRow([`Total Present: ${present.length}`, '']);
    summaryRow.getCell(1).font = { bold: true };

    return Buffer.from(await workbook.xlsx.writeBuffer());
  }
}

export const testingService = new TestingService();
