import { PUBLIC_API_URL } from '$env/static/public';

export async function getSwingPrecisionScan() {
  const response = await fetch(`${PUBLIC_API_URL}/api/v1/analysis/scan/swing-precision`);
  if (!response.ok) {
    throw new Error('Failed to fetch swing precision scan results');
  }
  const data = await response.json();
  return data;
}
