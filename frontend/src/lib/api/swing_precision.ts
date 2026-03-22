export async function getSwingPrecisionScan() {
  const response = await fetch(`/api/v1/analysis/scan/swing-precision`);
  if (!response.ok) {
    throw new Error('Failed to fetch swing precision scan results');
  }
  const data = await response.json();
  return data;
}
