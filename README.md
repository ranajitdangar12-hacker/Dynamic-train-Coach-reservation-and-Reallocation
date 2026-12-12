# Dynamic Train Coach Reservation and Reallocation

A Python railway reservation system where train coaches are represented using a **singly linked list**, supporting dynamic coach insertion/removal, berth-aware seat allocation, category-wise waiting lists, and priority-preserving passenger reallocation.

---

## Problem Statement

Develop a railway reservation system in which train coaches are represented using a singly linked list. Coaches can be added, removed, or rearranged depending on operational requirements.

---

## Requirements Implemented

1. **Coach Structure**: Each coach (`CoachNode`) stores a unique `coach_no`, `coach_type`, `capacity`, and `passengers` list.
2. **Coach Categories**: Supports `Sleeper`, `AC`, and `General` coach categories.
3. **Reservation & Cancellation**: Supports booking seats (`reserve_passenger`) and cancelling by PNR (`cancel_reservation`).
4. **Separate Waiting Lists**: Maintains independent FIFO waiting lists (`collections.deque`) for `Sleeper`, `AC`, and `General`.
5. **Senior Citizen Lower Berth Preference**: Passengers aged **60 or above** are assigned an available `Lower` berth when available in `Sleeper` or `AC` coaches.
6. **Automatic Waiting List Promotion**: Freed seats (from cancellations or newly added coaches) are automatically allocated to eligible waiting passengers in the same category.
7. **Dynamic Coach Insertion**: Insert a new coach at any 1-based position in the train (`insert_coach`).
8. **Dynamic Coach Removal**: Remove any existing coach by coach number (`remove_coach`).
9. **Priority-Preserving Reallocation**: Passengers affected by coach removal are reallocated to other coaches of the same category first, preserving their booking priority over new waiting-list requests.
10. **Waiting List Fallback**: Any affected passengers who cannot be accommodated are placed at the front of the appropriate category waiting list.

---

## Concepts Used

- **Singly Linked List**: Each train coach is a `CoachNode` with a `next` pointer, allowing dynamic insertion at any position and removal without shifting arrays.
- **Object-Oriented Programming (OOP)**: Encapsulation of entities into `Passenger`, `CoachNode`, and `TrainReservationSystem` classes.
- **Queue / Deque (`collections.deque`)**: FIFO waiting lists per coach category (`Sleeper`, `AC`, `General`), with `appendleft()` used to preserve priority for reallocated passengers.
- **Dictionaries & Lists**: Category-to-waiting-list mapping (`dict`), seat-to-berth mapping (`dict`), and per-coach passenger/free-seat tracking (`list`).
- **Greedy / Priority-Based Allocation**: Berth preference logic for senior citizens (age `>= 60` prioritized for `Lower` berths) and priority reallocation on coach removal.

---

## Project Structure

- [train_reservation.py](train_reservation.py) — Complete implementation including `Passenger`, `CoachNode`, `TrainReservationSystem`, `run_demo()`, and interactive CLI `main()`.
- [README.md](README.md) — Project documentation, usage instructions, and sample output.

---

## How to Run

### Interactive Menu
```bash
python train_reservation.py
```

### Menu Options
1. Insert Coach (at any position or at the end)
2. Remove Coach (triggers automatic reallocation)
3. Reserve Passenger
4. Cancel Reservation (by PNR)
5. View Coach Sequence
6. View Coach-wise Passenger Details
7. View Seat Occupancy Statistics
8. View Category-wise Waiting Lists
9. View Passenger Reallocation Report
10. Run Sample Demo
0. Exit

### Run Sample Demo Directly
```bash
python -c "import train_reservation; train_reservation.run_demo()"
```

---

## Sample Output (`run_demo()`)

```text
=== Coach Sequence ===
[S2 (Sleeper, 2/2)] -> [A1 (AC, 0/2)] -> [G1 (General, 0/2)] -> None

=== Coach-wise Passenger Details ===

Coach S2 (Sleeper) - 2/2 occupied:
  PNR:1004 | Karan (Age:40) | Coach:S2 Seat:1 (Lower)
  PNR:1005 | Meena (Age:62) | Coach:S2 Seat:2 (Middle)

Coach A1 (AC) - 0/2 occupied:
  (Empty)

Coach G1 (General) - 0/2 occupied:
  (Empty)

=== Seat Occupancy Statistics ===
  Sleeper : 2/2 seats occupied (100.0%)
  AC      : 0/2 seats occupied (0.0%)
  General : 0/2 seats occupied (0.0%)
  Total   : 2/6 seats occupied (33.3%)

=== Category-wise Waiting Lists ===
  Sleeper (3 waiting):
    1. PNR:1002 | Ramesh (Age:65)
    2. PNR:1003 | Sita (Age:34)
    3. PNR:1006 | Raj (Age:30)
  AC (0 waiting):
    (None)
  General (0 waiting):
    (None)

=== Passenger Reallocation Report ===
--- Removed Coach S1 (Sleeper) | Affected Passengers: 3 ---
  Placed PNR 1002 (Ramesh) -> Sleeper Waiting List (priority preserved)
  Placed PNR 1003 (Sita) -> Sleeper Waiting List (priority preserved)
  Placed PNR 1006 (Raj) -> Sleeper Waiting List (priority preserved)
```
