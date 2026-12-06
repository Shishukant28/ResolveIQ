const API_BASE = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';

export function getStoredToken(): string | null {
  return localStorage.getItem('resolveiq_token');
}

export async function apiFetch<T = any>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getStoredToken();
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
    ...(options.headers as Record<string, string>),
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });
  if (!response.ok) {
    let errDetail = `HTTP Error ${response.status}`;
    try {
      const errJson = await response.json();
      errDetail = errJson.detail || errDetail;
    } catch {
      // fallback
    }
    throw new Error(errDetail);
  }
  return response.json();
}

export function getReportDownloadUrl(
  reportType: string,
  format: 'pdf' | 'xlsx',
  category: string = 'All',
  department: string = 'All'
): string {
  const params = new URLSearchParams({ format, category, department });
  return `${API_BASE}/api/v1/analytics/reports/${reportType}?${params.toString()}`;
}

export async function downloadAuthenticatedReport(
  reportType: string,
  format: 'pdf' | 'xlsx',
  category: string = 'All',
  department: string = 'All'
): Promise<void> {
  const token = getStoredToken();
  const url = getReportDownloadUrl(reportType, format, category, department);
  const res = await fetch(url, {
    headers: token ? { Authorization: `Bearer ${token}` } : {},
  });
  if (!res.ok) {
    throw new Error(`Failed to export ${format.toUpperCase()} report`);
  }
  const blob = await res.blob();
  const link = document.createElement('a');
  link.href = URL.createObjectURL(blob);
  link.download = `ResolveIQ_${reportType}.${format}`;
  document.body.appendChild(link);
  link.click();
  link.remove();
}
