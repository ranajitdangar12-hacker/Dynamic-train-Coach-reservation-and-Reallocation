from collections import deque


VALID_CATEGORIES = ("Sleeper", "AC", "General")


class Passenger:
    """Represents a passenger with booking and berth details."""

    def __init__(self, pnr, name, age, category):
        self.pnr = pnr
        self.name = name
        self.age = age
        self.category = category
        self.coach_no = None
        self.seat_no = None
        self.berth = None

    def __repr__(self):
        return (
            f"PNR:{self.pnr} | {self.name} (Age:{self.age}) | "
            f"Coach:{self.coach_no} Seat:{self.seat_no} ({self.berth})"
        )


class CoachNode:
    """Singly linked list node representing a train coach."""

    def __init__(self, coach_no, coach_type, capacity):
        self.coach_no = coach_no
        self.coach_type = coach_type
        self.capacity = capacity
        self.passengers = []
        self.next = None

        # Precompute seat -> berth mapping
        self.seat_berths = {}
        for seat in range(1, capacity + 1):
            if coach_type == "General":
                self.seat_berths[seat] = "General"
            else:
                berths = ("Lower", "Middle", "Upper")
                self.seat_berths[seat] = berths[(seat - 1) % 3]

        self.free_seats = list(range(1, capacity + 1))

    def has_free_seat(self):
        return len(self.free_seats) > 0

    def allocate_seat(self, passenger):
        """Allocate a seat, preferring Lower berth for passengers aged 60+."""
        if not self.free_seats:
            return False

        chosen_seat = None
        if passenger.age >= 60 and self.coach_type != "General":
            for seat in self.free_seats:
                if self.seat_berths[seat] == "Lower":
                    chosen_seat = seat
                    break

        if chosen_seat is None:
            chosen_seat = self.free_seats[0]

        self.free_seats.remove(chosen_seat)
        passenger.coach_no = self.coach_no
        passenger.seat_no = chosen_seat
        passenger.berth = self.seat_berths[chosen_seat]
        self.passengers.append(passenger)
        return True

    def remove_passenger(self, pnr):
        """Remove a passenger by PNR and free their seat."""
        for i, p in enumerate(self.passengers):
            if p.pnr == pnr:
                self.free_seats.append(p.seat_no)
                self.free_seats.sort()
                return self.passengers.pop(i)
        return None


class TrainReservationSystem:
    """Manages train coaches (singly linked list), reservations, and reallocations."""

    def __init__(self):
        self.head = None
        self.waiting_lists = {cat: deque() for cat in VALID_CATEGORIES}
        self.pnr_counter = 1001
        self.reallocation_report = []

    def _find_coach(self, coach_no):
        curr = self.head
        while curr:
            if curr.coach_no == coach_no:
                return curr
            curr = curr.next
        return None

    def insert_coach(self, coach_no, coach_type, capacity, position=None):
        """Insert a new coach at any 1-based position (or at the end)."""
        if coach_type not in VALID_CATEGORIES:
            print(f"Invalid coach type '{coach_type}'. Choose from {VALID_CATEGORIES}.")
            return False
        if capacity <= 0:
            print("Capacity must be greater than 0.")
            return False
        if self._find_coach(coach_no):
            print(f"Coach '{coach_no}' already exists.")
            return False

        new_node = CoachNode(coach_no, coach_type, capacity)

        if self.head is None or (position is not None and position <= 1):
            new_node.next = self.head
            self.head = new_node
        else:
            curr = self.head
            idx = 1
            while curr.next and (position is None or idx < position - 1):
                curr = curr.next
                idx += 1
            new_node.next = curr.next
            curr.next = new_node

        print(f"Coach {coach_no} ({coach_type}, Cap: {capacity}) added.")
        # Allocate any waiting passengers of this category to the newly added coach
        self.allocate_from_waiting_list(coach_type)
        return True

    def remove_coach(self, coach_no):
        """Remove an existing coach and reallocate its passengers."""
        if self.head is None:
            print("Train has no coaches.")
            return False

        prev = None
        curr = self.head
        while curr and curr.coach_no != coach_no:
            prev = curr
            curr = curr.next

        if curr is None:
            print(f"Coach '{coach_no}' not found.")
            return False

        # Unlink the coach from the singly linked list
        if prev is None:
            self.head = curr.next
        else:
            prev.next = curr.next

        affected = curr.passengers
        category = curr.coach_type
        self.reallocation_report.append(
            f"--- Removed Coach {coach_no} ({category}) | Affected Passengers: {len(affected)} ---"
        )

        # Reallocate affected passengers in booking order (priority over new waiting-list requests)
        unaccommodated = []
        for passenger in affected:
            if self._assign_to_available_coach(passenger):
                self.reallocation_report.append(
                    f"  Reallocated PNR {passenger.pnr} ({passenger.name}) -> "
                    f"Coach {passenger.coach_no}, Seat {passenger.seat_no} ({passenger.berth})"
                )
            else:
                passenger.coach_no = None
                passenger.seat_no = None
                passenger.berth = None
                unaccommodated.append(passenger)

        # Place unaccommodated passengers at the front of the waiting list to preserve priority
        for passenger in reversed(unaccommodated):
            self.waiting_lists[category].appendleft(passenger)
            self.reallocation_report.append(
                f"  Placed PNR {passenger.pnr} ({passenger.name}) -> "
                f"{category} Waiting List (priority preserved)"
            )

        print(f"Coach {coach_no} removed. Reallocation complete.")
        return True

    def _assign_to_available_coach(self, passenger):
        curr = self.head
        while curr:
            if curr.coach_type == passenger.category and curr.has_free_seat():
                return curr.allocate_seat(passenger)
            curr = curr.next
        return False

    def reserve_passenger(self, name, age, category):
        """Reserve a seat for a passenger or place them in the category waiting list."""
        if category not in VALID_CATEGORIES:
            print(f"Invalid category '{category}'. Choose from {VALID_CATEGORIES}.")
            return None

        pnr = self.pnr_counter
        self.pnr_counter += 1
        passenger = Passenger(pnr, name, age, category)

        if self._assign_to_available_coach(passenger):
            print(f"Confirmed: {passenger}")
        else:
            self.waiting_lists[category].append(passenger)
            pos = len(self.waiting_lists[category])
            print(f"Waiting List ({category} #{pos}): PNR:{pnr} | {name} (Age:{age})")
        return pnr

    def cancel_reservation(self, pnr):
        """Cancel a reservation by PNR and allocate freed seat to waiting list."""
        curr = self.head
        while curr:
            removed = curr.remove_passenger(pnr)
            if removed:
                print(f"Cancelled: PNR {pnr} ({removed.name}) from Coach {curr.coach_no}.")
                self.allocate_from_waiting_list(curr.coach_type)
                return True
            curr = curr.next

        # Check waiting lists if not found in coaches
        for cat, wl in self.waiting_lists.items():
            for p in list(wl):
                if p.pnr == pnr:
                    wl.remove(p)
                    print(f"Cancelled: PNR {pnr} ({p.name}) from {cat} Waiting List.")
                    return True

        print(f"PNR {pnr} not found.")
        return False

    def allocate_from_waiting_list(self, category):
        """Allocate newly available seats to eligible waiting passengers."""
        wl = self.waiting_lists[category]
        while wl:
            next_passenger = wl[0]
            if self._assign_to_available_coach(next_passenger):
                wl.popleft()
                print(f"WL Promoted -> {next_passenger}")
            else:
                break

    # --- Expected Output Methods ---

    def display_coach_sequence(self):
        print("\n=== Coach Sequence ===")
        if not self.head:
            print("No coaches in the train.")
            return
        parts = []
        curr = self.head
        while curr:
            parts.append(f"[{curr.coach_no} ({curr.coach_type}, {len(curr.passengers)}/{curr.capacity})]")
            curr = curr.next
        print(" -> ".join(parts) + " -> None")

    def display_coach_passengers(self):
        print("\n=== Coach-wise Passenger Details ===")
        if not self.head:
            print("No coaches in the train.")
            return
        curr = self.head
        while curr:
            print(f"\nCoach {curr.coach_no} ({curr.coach_type}) - {len(curr.passengers)}/{curr.capacity} occupied:")
            if not curr.passengers:
                print("  (Empty)")
            else:
                for p in curr.passengers:
                    print(f"  {p}")
            curr = curr.next

    def display_occupancy_stats(self):
        print("\n=== Seat Occupancy Statistics ===")
        total_cap = 0
        total_occ = 0
        cat_stats = {cat: [0, 0] for cat in VALID_CATEGORIES}

        curr = self.head
        while curr:
            occ = len(curr.passengers)
            total_cap += curr.capacity
            total_occ += occ
            cat_stats[curr.coach_type][0] += occ
            cat_stats[curr.coach_type][1] += curr.capacity
            curr = curr.next

        for cat, (occ, cap) in cat_stats.items():
            pct = (occ / cap * 100) if cap > 0 else 0.0
            print(f"  {cat:<8}: {occ}/{cap} seats occupied ({pct:.1f}%)")
        total_pct = (total_occ / total_cap * 100) if total_cap > 0 else 0.0
        print(f"  Total   : {total_occ}/{total_cap} seats occupied ({total_pct:.1f}%)")

    def display_waiting_lists(self):
        print("\n=== Category-wise Waiting Lists ===")
        for cat, wl in self.waiting_lists.items():
            print(f"  {cat} ({len(wl)} waiting):")
            if not wl:
                print("    (None)")
            else:
                for idx, p in enumerate(wl, 1):
                    print(f"    {idx}. PNR:{p.pnr} | {p.name} (Age:{p.age})")

    def display_reallocation_report(self):
        print("\n=== Passenger Reallocation Report ===")
        if not self.reallocation_report:
            print("  No coach removals / reallocations recorded.")
        else:
            for line in self.reallocation_report:
                print(line)


def run_demo():
    """Demonstrates all requirements for quick verification."""
    system = TrainReservationSystem()

    # 1 & 2 & 7: Insert coaches at positions
    system.insert_coach("S1", "Sleeper", 3)
    system.insert_coach("A1", "AC", 2)
    system.insert_coach("G1", "General", 2)
    system.insert_coach("S2", "Sleeper", 2, position=2)

    # 3, 4, 5: Reserve passengers (including senior citizen 60+ lower berth preference & waiting list)
    p1 = system.reserve_passenger("Amit", 28, "Sleeper")
    p2 = system.reserve_passenger("Ramesh", 65, "Sleeper")  # Senior citizen -> Lower berth
    p3 = system.reserve_passenger("Sita", 34, "Sleeper")
    p4 = system.reserve_passenger("Karan", 40, "Sleeper")
    p5 = system.reserve_passenger("Meena", 62, "Sleeper")
    p6 = system.reserve_passenger("Raj", 30, "Sleeper")    # Goes to Sleeper Waiting List

    # 6: Cancel reservation -> promotes waiting passenger
    system.cancel_reservation(p1)

    # 8, 9, 10: Remove coach S1 -> reallocate passengers to S2 or waiting list
    system.remove_coach("S1")

    # Expected Outputs
    system.display_coach_sequence()
    system.display_coach_passengers()
    system.display_occupancy_stats()
    system.display_waiting_lists()
    system.display_reallocation_report()


def main():
    system = TrainReservationSystem()
    while True:
        print("\n--- Dynamic Train Coach Reservation System ---")
        print("1. Insert Coach")
        print("2. Remove Coach")
        print("3. Reserve Passenger")
        print("4. Cancel Reservation")
        print("5. View Coach Sequence")
        print("6. View Coach-wise Passenger Details")
        print("7. View Seat Occupancy Statistics")
        print("8. View Category-wise Waiting Lists")
        print("9. View Passenger Reallocation Report")
        print("10. Run Sample Demo")
        print("0. Exit")

        choice = input("Enter choice: ").strip()
        if choice == "1":
            cno = input("Coach Number (e.g. S1): ").strip()
            ctype = input("Coach Type (Sleeper/AC/General): ").strip()
            cap = int(input("Capacity: ").strip())
            pos_str = input("Position (1-based, or Enter for end): ").strip()
            pos = int(pos_str) if pos_str else None
            system.insert_coach(cno, ctype, cap, pos)
        elif choice == "2":
            cno = input("Coach Number to remove: ").strip()
            system.remove_coach(cno)
        elif choice == "3":
            name = input("Passenger Name: ").strip()
            age = int(input("Age: ").strip())
            cat = input("Category (Sleeper/AC/General): ").strip()
            system.reserve_passenger(name, age, cat)
        elif choice == "4":
            pnr = int(input("Enter PNR to cancel: ").strip())
            system.cancel_reservation(pnr)
        elif choice == "5":
            system.display_coach_sequence()
        elif choice == "6":
            system.display_coach_passengers()
        elif choice == "7":
            system.display_occupancy_stats()
        elif choice == "8":
            system.display_waiting_lists()
        elif choice == "9":
            system.display_reallocation_report()
        elif choice == "10":
            run_demo()
        elif choice == "0":
            print("Exiting.")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
