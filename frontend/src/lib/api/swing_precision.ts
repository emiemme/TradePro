import { apiFetch } from './config';

export async function getSwingPrecisionScan() {
  return apiFetch('/analysis/scan/swing-precision');
}
