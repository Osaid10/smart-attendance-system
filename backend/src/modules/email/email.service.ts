import nodemailer, { Transporter } from 'nodemailer';
import { config } from '../../config';
import { logger } from '../../config/logger';
import { RecognitionEmailPayload } from './email.types';
import {
  recognitionEmailHtml,
  recognitionEmailSubject,
  recognitionEmailText,
} from './email.templates';

/**
 * Email service for recognition notifications.
 *
 * Goals:
 *  - Never throw from the recognition flow because of email. Every send is
 *    wrapped and returns boolean success.
 *  - Dedupe per-student on a rolling window (config.email.cooldownMs) so a
 *    student standing through several consecutive snapshots only gets one
 *    email per session.
 *  - Lazy-connect: `createTransport` runs only on the first send, so the
 *    backend boots cleanly when EMAIL_ENABLED=false.
 */
class EmailService {
  private transporter: Transporter | null = null;
  private transporterInitAttempted = false;
  // studentId -> last-send timestamp (ms since epoch). In-memory only; resets
  // on backend restart, which is the right behaviour for a demo.
  private readonly recentlyEmailed: Map<string, number> = new Map();

  isEnabled(): boolean {
    return config.email.enabled && Boolean(config.email.user && config.email.pass);
  }

  /**
   * Ensure the transporter exists; returns null if email is disabled or
   * credentials are missing. Creating the transporter does NOT connect —
   * connection happens on the first sendMail() call.
   */
  private getTransporter(): Transporter | null {
    if (!this.isEnabled()) return null;
    if (this.transporter) return this.transporter;
    if (this.transporterInitAttempted) return null;
    this.transporterInitAttempted = true;
    try {
      this.transporter = nodemailer.createTransport({
        host: config.email.host,
        port: config.email.port,
        secure: config.email.port === 465, // 587 uses STARTTLS, 465 uses TLS
        auth: {
          user: config.email.user,
          // Gmail ignores the spaces in app passwords, but strip them anyway.
          pass: config.email.pass.replace(/\s+/g, ''),
        },
      });
      logger.info(
        `Email service enabled via ${config.email.host}:${config.email.port} as ${config.email.user}`,
      );
      return this.transporter;
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      logger.warn(`Email transporter init failed: ${msg}`);
      return null;
    }
  }

  /**
   * Fire a recognition notification. Returns true on success, false on any
   * failure (disabled, cooldown, SMTP error). The caller should use
   * .catch(logger.warn) since we already log; this contract just lets the
   * caller mark the student in the outgoing response.
   */
  async sendRecognitionEmail(payload: RecognitionEmailPayload): Promise<boolean> {
    if (!this.isEnabled()) return false;
    if (payload.recognition.confidence < config.email.minConfidence) {
      logger.debug(
        `Email skipped for ${payload.student.email}: confidence ` +
        `${payload.recognition.confidence.toFixed(1)}% < minConfidence ` +
        `${config.email.minConfidence}%`,
      );
      return false;
    }

    // Cooldown
    const now = Date.now();
    const last = this.recentlyEmailed.get(payload.student.id);
    if (last && now - last < config.email.cooldownMs) {
      const secsLeft = Math.ceil((config.email.cooldownMs - (now - last)) / 1000);
      logger.debug(
        `Email skipped for ${payload.student.email}: in cooldown, ` +
        `${secsLeft}s remaining`,
      );
      return false;
    }

    const transporter = this.getTransporter();
    if (!transporter) return false;

    try {
      const attachments: any[] = [];
      if (payload.annotatedImageBase64) {
        attachments.push({
          filename: 'snapshot.jpg',
          content: Buffer.from(payload.annotatedImageBase64, 'base64'),
          contentType: 'image/jpeg',
          cid: 'snapshot', // referenced as <img src="cid:snapshot"> in the HTML body
        });
      }
      if (payload.excelBuffer) {
        const date = new Date().toLocaleDateString('en-GB').replace(/\//g, '-');
        attachments.push({
          filename: `Attendance_${date}.xlsx`,
          content: payload.excelBuffer,
          contentType: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        });
      }

      await transporter.sendMail({
        from: `"${config.email.senderName}" <${config.email.user}>`,
        to: payload.student.email,
        subject: recognitionEmailSubject(payload),
        text: recognitionEmailText(payload),
        html: recognitionEmailHtml(payload),
        attachments,
      });

      // Mark sent AFTER success so a failed send doesn't lock the student
      // out for the cooldown window.
      this.recentlyEmailed.set(payload.student.id, now);
      logger.info(
        `Recognition email sent to ${payload.student.email} (studentId=${payload.student.id})`,
      );
      return true;
    } catch (err) {
      const msg = err instanceof Error ? err.message : String(err);
      logger.warn(`Recognition email to ${payload.student.email} failed: ${msg}`);
      return false;
    }
  }
}

export const emailService = new EmailService();
