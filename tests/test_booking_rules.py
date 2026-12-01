from app.booking_rules import booking_error, places_remaining


def test_places_remaining():
    # Capacity 10, with bookings of 2 and 3 places: 5 should be left
    assert places_remaining(10, [2, 3]) == 5


def test_valid_booking_has_no_error():
    # Capacity 10, no bookings yet: booking 2 places should be allowed (no error)
    assert booking_error(10, [], 2) is None


def test_full_event_is_rejected():
    # Capacity 5, already full with one booking of 5: booking 1 more should be rejected
    assert booking_error(5, [5], 1) is not None


def test_party_size_of_one_is_allowed():
    assert booking_error(10, [], 1) is None


def test_party_size_of_zero_is_rejected_with_exact_message():
    assert booking_error(10, [], 0) == "Please book at least one place."


def test_party_size_at_maximum_is_allowed():
    assert booking_error(10, [], 4) is None


def test_party_size_one_above_maximum_is_rejected_with_exact_message():
    assert booking_error(10, [], 5) == "You can book at most 4 places."


def test_custom_max_party_is_respected():
    # max_party 6: 6 is allowed, 7 is rejected and the message names the custom limit
    assert booking_error(10, [], 6, max_party=6) is None
    assert booking_error(10, [], 7, max_party=6) == "You can book at most 6 places."


def test_booking_that_exactly_fills_the_event_is_allowed():
    # Capacity 5 with 2 + 1 booked leaves 2: booking exactly 2 fills it
    assert booking_error(5, [2, 1], 2) is None


def test_booking_one_over_remaining_is_rejected_with_exact_message():
    assert booking_error(5, [2, 1], 3) == "Sorry, there are not enough places left."
