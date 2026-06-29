export interface RecognitionEmailPayload {
  student: {
    id: string;
    firstName: string;
    lastName: string;
    email: string;
    registrationNumber: string;
  };
  recognition: {
    confidence: number; // 0-100
    distance?: number;
    matchMethod?: string;
  };
  // Data-URI-free base64 bytes of the annotated snapshot, or undefined if the
  // AI service didn't produce one for this recognition (e.g. a pure embedding
  // query with no image output).
  annotatedImageBase64?: string;
  // Excel attendance sheet (present students only) — attached as .xlsx
  excelBuffer?: Buffer;
  // Human-friendly stamp e.g. "16 April 2026, 13:42".
  recognisedAtText: string;
}
