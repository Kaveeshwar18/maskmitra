/** Words for the dashboard. */

export const TYPE_NAMES: Record<string, string> = {
  AADHAAR: "Aadhaar",
  PAN: "PAN",
  PHONE: "Phone",
  EMAIL: "Email",
  UPI: "UPI ID",
  IFSC: "IFSC",
  API_KEY: "API key",
  PASSWORD: "Password",
  NAME: "Name",
  ADDRESS: "Address",
};

/** "2026-12-22" becomes "22 Dec 2026", or "22 Dec" for the narrow chart axis. */
export function showDay(day: string, withYear = true): string {
  return new Date(`${day}T00:00:00Z`).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: withYear ? "numeric" : undefined,
    timeZone: "UTC", // the day is already the right one, so no time zone may move it
  });
}
