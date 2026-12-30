// Vehicles ROAM has not fitted or measured (owner, 2026-12-30).
// Never claim compatibility for these; ask the customer to confirm fitment first.
const UNCONFIRMED_VEHICLES = ['renault-trafic', 'nissan-primastar'];

export const isFitmentConfirmed = (vehicleId: string) => !UNCONFIRMED_VEHICLES.includes(vehicleId);
