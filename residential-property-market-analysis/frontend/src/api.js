const numeric = value => typeof value === 'number' && Number.isFinite(value);
const interval = value => value && numeric(value.lower) && numeric(value.upper) && value.lower >= 0 && value.upper >= value.lower;

export function resolveApi({hostname, configured, environment}) {
  const local = ['localhost', '127.0.0.1', '[::1]', '::1'].includes(hostname);
  return (environment || configured || (local ? 'http://127.0.0.1:8000' : '')).replace(/\/$/, '');
}

export function validPrediction(value) {
  return value && numeric(value.prediction) && value.prediction >= 0 && interval(value) &&
    Array.isArray(value.warnings) && value.warnings.every(item => typeof item === 'string') &&
    (value.cqr == null || interval(value.cqr)) &&
    (value.explanation == null || (Array.isArray(value.explanation.features) &&
      value.explanation.features.every(item => typeof item.feature === 'string' && numeric(item.contribution))));
}

export async function requestJSON(url, {signal, ...options} = {}, timeout = 30000) {
  const controller = new AbortController();
  const abort = () => controller.abort();
  if (signal?.aborted) controller.abort();
  signal?.addEventListener('abort', abort, {once:true});
  const timer = setTimeout(abort, timeout);
  try {
    const response = await fetch(url, {...options, signal:controller.signal});
    const body = await response.json().catch(() => null);
    if (!response.ok) {
      throw new Error(typeof body?.detail === 'string' ? body.detail :
        response.status === 422 ? 'Vui lòng kiểm tra lại các trường đã nhập.' : 'Máy chủ chưa xử lý được yêu cầu. Vui lòng thử lại.');
    }
    if (!body) throw new Error('Máy chủ trả dữ liệu chưa hợp lệ. Vui lòng thử lại.');
    return body;
  } catch (error) {
    if (signal?.aborted) throw new DOMException('Request cancelled', 'AbortError');
    if (controller.signal.aborted) throw new Error('Máy chủ phản hồi quá lâu. Vui lòng thử lại.');
    if (error instanceof TypeError) throw new Error('Không thể kết nối tới máy chủ. Vui lòng thử lại.');
    throw error;
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener('abort', abort);
  }
}
