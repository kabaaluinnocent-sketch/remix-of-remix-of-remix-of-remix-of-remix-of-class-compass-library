import { dispositionFilename, testDocumentPreviewUrl } from './test-document-proxy';
import { googleDocument } from './google-documents';
import { documentMimeType } from './document-formats';

export function downloadFileName(fileUrl: string) {
  try {
    const parsed = new URL(fileUrl, window.location.origin);
    const source = parsed.searchParams.get('url');
    if (parsed.pathname === '/api/public/test-document' && source) return downloadFileName(source);
    const key = parsed.searchParams.get('key');
    if (key) return key.split('/').pop() || 'document';
    if (parsed.hostname === 'api.tutorview.net' && parsed.pathname === '/api/v1/main/r2_file') {
      return parsed.searchParams.get('file')?.split('/').pop() || 'document';
    }
  } catch { /* Preserve legacy filenames, including literal hash characters. */ }
  return decodeURIComponent(fileUrl.split('/').pop() ?? '') || 'document';
}

// Saves the whole file, not single pages. Google handles its own download/permission prompts.
export async function downloadFile(fileUrl: string) {
  const google = googleDocument(fileUrl);
  if (google) {
    const anchor = document.createElement('a');
    anchor.href = google.downloadUrl;
    anchor.target = '_blank';
    anchor.rel = 'noopener noreferrer';
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    return true;
  }
  try {
    const response = await fetch(testDocumentPreviewUrl(fileUrl));
    if (!response.ok) throw new Error('File unavailable');
    if (/text\/html|application\/json/i.test(response.headers?.get('content-type') ?? '')) throw new Error('Source returned a web page');
    const filename = dispositionFilename(response.headers?.get('content-disposition') ?? null) || downloadFileName(fileUrl).split('?')[0] || 'document';
    const original = await response.blob();
    const mime = documentMimeType(filename);
    const blob = mime ? new Blob([original], { type: mime }) : original;
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = filename;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 60000);
    return true;
  } catch {
    return false;
  }
}
