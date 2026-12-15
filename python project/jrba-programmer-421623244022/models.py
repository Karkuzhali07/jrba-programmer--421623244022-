"""Parcel classes and the in-memory parcel hub for VPS."""

import math
import re


class InvalidStatusError(Exception):
    """Raised when a parcel status change is not allowed."""


class Parcel:
    """Base class for one VPS parcel."""

    def __init__(self, parcel_id, sender, destination, weight_kg):
        if not isinstance(parcel_id, str) or re.fullmatch(r"VPS\d{4}", parcel_id) is None:
            raise ValueError("parcel_id must be VPS followed by exactly 4 digits")

        sender = sender.strip() if isinstance(sender, str) else ""
        destination = destination.strip() if isinstance(destination, str) else ""
        if sender == "":
            raise ValueError("sender must not be empty")
        if destination == "":
            raise ValueError("destination must not be empty")

        if isinstance(weight_kg, bool) or not isinstance(weight_kg, (int, float)):
            raise ValueError("weight_kg must be a number")
        if not math.isfinite(weight_kg) or weight_kg <= 0 or weight_kg > 30:
            raise ValueError("weight_kg must be greater than 0 and at most 30")

        self.parcel_id = parcel_id
        self.sender = sender
        self.destination = destination
        self.weight_kg = weight_kg
        self.status = "BOOKED"
        self.history = ["BOOKED"]

    def billable_kg(self):
        """Return the actual weight rounded up, with a minimum of 1 kg."""
        return max(1, math.ceil(self.weight_kg))

    def charge(self):
        """Calculate a charge; subclasses provide the service price."""
        raise NotImplementedError

    def advance(self):
        """Move a parcel to its next normal delivery status."""
        next_status = {
            "BOOKED": "IN_TRANSIT",
            "IN_TRANSIT": "OUT_FOR_DELIVERY",
            "OUT_FOR_DELIVERY": "DELIVERED",
        }
        if self.status not in next_status:
            raise InvalidStatusError("Parcel cannot be advanced from " + self.status)

        self.status = next_status[self.status]
        self.history.append(self.status)

    def mark_returned(self):
        """Return a parcel only while it is in the delivery process."""
        if self.status not in ("IN_TRANSIT", "OUT_FOR_DELIVERY"):
            raise InvalidStatusError("Parcel cannot be returned from " + self.status)

        self.status = "RETURNED"
        self.history.append(self.status)

    def to_dict(self):
        """Return the parcel fields as a JSON-friendly dictionary."""
        return {
            "parcel_id": self.parcel_id,
            "sender": self.sender,
            "destination": self.destination,
            "service": self.service,
            "weight_kg": self.weight_kg,
            "charge": self.charge(),
        }


# AI-assisted (VS Code AI), checked by me
class StandardParcel(Parcel):
    """Standard delivery parcel."""

    service = "standard"

    def charge(self):
        """Return 40 rupees plus 20 rupees per billable kilogram."""
        return 40 + 20 * self.billable_kg()

    def __repr__(self):
        return (
            f"StandardParcel('{self.parcel_id}', '{self.destination}', "
            f"{self.weight_kg} kg, {self.status})"
        )


# AI-assisted (VS Code AI), checked by me
class ExpressParcel(Parcel):
    """Express delivery parcel."""

    service = "express"

    def charge(self):
        """Return 60 rupees plus 30 rupees per billable kilogram."""
        return 60 + 30 * self.billable_kg()

    def __repr__(self):
        return (
            f"ExpressParcel('{self.parcel_id}', '{self.destination}', "
            f"{self.weight_kg} kg, {self.status})"
        )


# AI-assisted (VS Code AI), checked by me
class FragileParcel(StandardParcel):
    """Fragile parcel that uses the standard charge plus handling."""

    service = "fragile"

    def charge(self):
        """Return the standard charge plus 25 rupees handling."""
        return super().charge() + 25

    def __repr__(self):
        return (
            f"FragileParcel('{self.parcel_id}', '{self.destination}', "
            f"{self.weight_kg} kg, {self.status})"
        )


class Hub:
    """Store parcels and provide VPS parcel operations."""

    def __init__(self, name):
        self.name = name
        self._parcels = {}
        self._insertion_order = []

    def add(self, parcel):
        """Add a parcel unless its identifier is already present."""
        if parcel.parcel_id in self._parcels:
            raise ValueError("Duplicate parcel id: " + parcel.parcel_id)
        self._parcels[parcel.parcel_id] = parcel
        self._insertion_order.append(parcel.parcel_id)

    def find(self, parcel_id):
        """Return a parcel by identifier, or None if it is absent."""
        return self._parcels.get(parcel_id)

    def parcels_for(self, destination):
        """Return parcels for a destination in the order they were added."""
        return [
            self._parcels[parcel_id]
            for parcel_id in self._insertion_order
            if self._parcels[parcel_id].destination == destination
        ]

    def count_by_status(self):
        """Count parcels by their current status."""
        counts = {}
        for parcel_id in self._insertion_order:
            status = self._parcels[parcel_id].status
            counts[status] = counts.get(status, 0) + 1
        return counts

    def total_revenue(self):
        """Return total charge, excluding parcels that are returned."""
        return sum(
            parcel.charge()
            for parcel in self._parcels.values()
            if parcel.status != "RETURNED"
        )

    def __len__(self):
        return len(self._parcels)

    def __iter__(self):
        for parcel_id in self._insertion_order:
            yield self._parcels[parcel_id]


# AI-assisted (VS Code AI), checked by me
def make_parcel(parcel_id, sender, destination, weight_kg, service):
    """Create the subclass matching a case-insensitive service name."""
    service_classes = {
        "standard": StandardParcel,
        "express": ExpressParcel,
        "fragile": FragileParcel,
    }
    if not isinstance(service, str):
        raise ValueError("Unknown service: " + str(service))

    normalized_service = service.strip().lower()
    parcel_class = service_classes.get(normalized_service)
    if parcel_class is None:
        raise ValueError("Unknown service: " + service.strip())

    return parcel_class(parcel_id, sender, destination, weight_kg)
