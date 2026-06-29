import { RecognitionEmailPayload } from './email.types';

/**
 * HTML body for a "you were marked present" email.
 *
 * The annotated snapshot is referenced by `cid:snapshot` so nodemailer renders
 * it inline — it shows up in the email body itself rather than as a separate
 * download the recipient has to click.
 *
 * Keep the markup simple: every email client renders HTML differently and
 * Gmail in particular strips a lot of CSS. Inline styles only, no external
 * sheets, no `<script>` or `<iframe>`.
 */
export function recognitionEmailHtml(p: RecognitionEmailPayload): string {
  const { student, recognition, recognisedAtText, annotatedImageBase64 } = p;
  const confidence = Math.round(recognition.confidence);

  const snapshotBlock = annotatedImageBase64
    ? `<p style="margin:20px 0 8px 0;font-size:13px;color:#64748b;">Snapshot used for the match:</p>
       <img src="cid:snapshot" alt="Annotated classroom snapshot"
            style="max-width:100%;border-radius:8px;border:1px solid #e2e8f0;" />`
    : '';

  return `
<!DOCTYPE html>
<html>
<body style="margin:0;padding:0;background:#f8fafc;font-family:-apple-system,Segoe UI,Roboto,sans-serif;color:#0f172a;">
  <div style="max-width:560px;margin:24px auto;background:#ffffff;border-radius:12px;border:1px solid #e2e8f0;overflow:hidden;">
    <div style="background:linear-gradient(135deg,#800020 0%,#9b1535 100%);padding:22px 28px;color:#ffffff;">
      <div style="font-size:13px;letter-spacing:2px;opacity:.8;text-transform:uppercase;">GIKI Smart Attendance</div>
      <div style="font-size:24px;font-weight:700;margin-top:6px;">You were marked present</div>
    </div>
    <div style="padding:28px;">
      <p style="margin:0 0 14px 0;font-size:15px;">
        Hi ${escapeHtml(student.firstName)},
      </p>
      <p style="margin:0 0 14px 0;font-size:15px;line-height:1.55;">
        Our classroom recognition system identified you in a test session and
        recorded your attendance. The details are below — if anything looks
        wrong, reply to this email and the tester will correct the record.
      </p>
      <table style="width:100%;margin-top:8px;border-collapse:collapse;font-size:14px;">
        <tr>
          <td style="padding:8px 0;color:#64748b;width:42%;">Registration #</td>
          <td style="padding:8px 0;font-weight:600;">${escapeHtml(student.registrationNumber)}</td>
        </tr>
        <tr>
          <td style="padding:8px 0;color:#64748b;">Recognised at</td>
          <td style="padding:8px 0;">${escapeHtml(recognisedAtText)}</td>
        </tr>
        <tr>
          <td style="padding:8px 0;color:#64748b;">Confidence</td>
          <td style="padding:8px 0;"><strong>${confidence}%</strong>${
            recognition.matchMethod ? ` <span style="color:#94a3b8;">(${escapeHtml(recognition.matchMethod)})</span>` : ''
          }</td>
        </tr>
      </table>
      ${snapshotBlock}
      <p style="margin:28px 0 0 0;font-size:12px;color:#94a3b8;line-height:1.5;">
        This is an automated notification from the FYP Smart Attendance demo at GIK Institute.
        You received this because your registration number is enrolled in the system.
      </p>
    </div>
  </div>
</body>
</html>`.trim();
}

export function recognitionEmailSubject(p: RecognitionEmailPayload): string {
  return `You were marked present — ${p.recognisedAtText}`;
}

/**
 * Plain-text fallback for email clients that block HTML. Gmail always sends
 * both to stay in spam-filter good graces.
 */
export function recognitionEmailText(p: RecognitionEmailPayload): string {
  const confidence = Math.round(p.recognition.confidence);
  return [
    `Hi ${p.student.firstName},`,
    ``,
    `The GIKI Smart Attendance system recognised you in a test session and recorded your attendance.`,
    ``,
    `Registration #: ${p.student.registrationNumber}`,
    `Recognised at:  ${p.recognisedAtText}`,
    `Confidence:     ${confidence}%`,
    ``,
    `If this is incorrect, reply to this email and the tester will update the record.`,
    ``,
    `— GIKI Smart Attendance (automated demo notification)`,
  ].join('\n');
}

function escapeHtml(s: string): string {
  return s
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}
