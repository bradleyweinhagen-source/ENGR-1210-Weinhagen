# =============================================================================
# main.py  -  Morse SEND / RECEIVE station (WEEK 10, with CALIBRATION)
#
# Marking guide for this file:
#   "# NEW"      = code that was added this week for calibration
#   "# CHANGED"  = a line from your old code that was edited
#   Everything else is your original code, untouched.
# =============================================================================

try:
    import hal_pico as hw
except ImportError:
    import hal_pc as hw

import morse_code
from morse_code import WORD_GAP_MS, DOT_MS, DASH_MS, SYMBOL_GAP_MS, LETTER_GAP_MS, encode_message

# =============================================================================
# WEEK9 Lab - you sent a word
# WEEK10 Lab - extend to send a whole message
# =============================================================================
def send_message(message):
    patterns = encode_message(message)

    for pattern in patterns:
        if pattern == ' ':
            hw.set_led_timed(False, WORD_GAP_MS - LETTER_GAP_MS)# this makes the word gap
        elif pattern == '?':
            print('?')
        else:
            for symbol in pattern:
                if symbol == '.':
                    hw.set_led_timed(True, DOT_MS)
                    hw.set_led_timed(False, SYMBOL_GAP_MS)
                elif symbol == '-':
                    hw.set_led_timed(True, DASH_MS)
                    hw.set_led_timed(False, SYMBOL_GAP_MS)

            hw.set_led_timed(False, LETTER_GAP_MS - SYMBOL_GAP_MS) # This makes the letter gap

# =============================================================================
# NEW - CALIBRATION (Algorithm Part A and Part B)
# =============================================================================

# NEW - settings you can change
SETTLE_MS = 500       # NEW - how many ms to wait after the LED changes, so the reading can settle
NUM_READINGS = 40     # NEW - how many readings we take and average for each measurement

# NEW - ONE function that does Part A and Part B. It only uses the hw functions
# (hw.set_led, hw.sleep_ms, hw.read_u16, hw.set_threshold, hw.set_band).
# Call it ONCE before receiving.
def calibrate():                                    # NEW - start of the calibrate function
    print("Calibrating... (LED will blink while it measures)")   # NEW - tell the user we started

    # ---------------- PART A: one threshold at the midpoint ----------------
    # dark: LED off
    hw.set_led(False)                               # NEW - turn the LED OFF so the sensor sees dark
    hw.sleep_ms(SETTLE_MS)                          # NEW - wait so the reading settles BEFORE we record
    total = 0                                       # NEW - running sum of the dark readings, starts at 0
    for i in range(NUM_READINGS):                   # NEW - repeat once for each reading we want
        total = total + hw.read_u16()               # NEW - read the sensor and add it to the sum
        hw.sleep_ms(morse_code.SAMPLE_MS)           # NEW - short pause between reads (the sample rate)
    dark_avg = total / NUM_READINGS                 # NEW - average = sum divided by how many readings

    # light: LED on
    hw.set_led(True)                                # NEW - turn the LED ON so the sensor sees light
    hw.sleep_ms(SETTLE_MS)                          # NEW - wait so the reading settles BEFORE we record
    total = 0                                       # NEW - reset the sum to 0 for the light readings
    for i in range(NUM_READINGS):                   # NEW - repeat once for each reading we want
        total = total + hw.read_u16()               # NEW - read the sensor and add it to the sum
        hw.sleep_ms(morse_code.SAMPLE_MS)           # NEW - short pause between reads
    lit_avg = total / NUM_READINGS                  # NEW - average of the light readings

    midpoint = (dark_avg + lit_avg) / 2             # NEW - the middle point halfway between dark and light
    hw.set_threshold(midpoint)                      # NEW - Part A: give the hardware ONE line to use
    print("  Part A: dark avg =", int(dark_avg), " light avg =", int(lit_avg),   # NEW - show the measured
          " threshold =", int(midpoint))            # NEW - dark, light and threshold (int drops decimals)

    # ---------------- PART B: test both sides, set TWO lines ----------------
    # dark side test (LED off)
    hw.set_led(False)                               # NEW - LED OFF again to test the dark side
    hw.sleep_ms(SETTLE_MS)                          # NEW - wait for the reading to settle
    dark_test = []                                  # NEW - empty list to remember every dark reading
    total = 0                                       # NEW - reset the sum to 0
    for i in range(NUM_READINGS):                   # NEW - repeat once for each reading
        value = hw.read_u16()                       # NEW - read the sensor into a variable
        dark_test.append(value)                     # NEW - save this reading in the list
        total = total + value                       # NEW - add this reading to the sum
        hw.sleep_ms(morse_code.SAMPLE_MS)           # NEW - short pause between reads
    dark_side_avg = total / NUM_READINGS            # NEW - average of this dark test

    # light side test (LED on)
    hw.set_led(True)                                # NEW - LED ON again to test the light side
    hw.sleep_ms(SETTLE_MS)                          # NEW - wait for the reading to settle
    lit_test = []                                   # NEW - empty list to remember every light reading
    total = 0                                       # NEW - reset the sum to 0
    for i in range(NUM_READINGS):                   # NEW - repeat once for each reading
        value = hw.read_u16()                       # NEW - read the sensor into a variable
        lit_test.append(value)                      # NEW - save this reading in the list
        total = total + value                       # NEW - add this reading to the sum
        hw.sleep_ms(morse_code.SAMPLE_MS)           # NEW - short pause between reads
    lit_side_avg = total / NUM_READINGS             # NEW - average of this light test

    # interference = the biggest distance any reading was from its side's average
    interference = 0                                       # NEW - start the interference at 0, we will raise it
    for value in dark_test:                         # NEW - look at each saved dark reading
        distance = abs(value - dark_side_avg)       # NEW - how far it is from the dark average (abs = no minus sign)
        if distance > interference:                        # NEW - is this the biggest distance so far?
            interference = distance                        # NEW - if yes, remember it as the interference
    for value in lit_test:                          # NEW - look at each saved light reading
        distance = abs(value - lit_side_avg)        # NEW - how far it is from the light average
        if distance > interference:                        # NEW - is this the biggest distance so far?
            interference = distance                        # NEW - if yes, remember it as the interference

    low_line = midpoint - interference                     # NEW - lower line: turn OFF below this
    high_line = midpoint + interference                    # NEW - upper line: turn ON above this
    hw.set_band(low_line, high_line)                # NEW - Part B: give the hardware TWO lines; between them it keeps the old state
    print("  Part B: interference =", int(interference),         # NEW - show the measured interference
          " lines =", int(low_line), "and", int(high_line))   # NEW - and the two lines

    hw.set_led(False)                               # NEW - leave the LED off when calibration is done
    print("Calibration done.")                      # NEW - tell the user we finished

# =============================================================================
# WEEK10 Lab - read the photo resistor and decode the message 
# =============================================================================

# Def recive(): Code was generated by Chat GPT Based off my prompt.
def receive():
    pattern = ""
    decoded = ""

    on_reads = 0
    off_reads = 0
    light_was_on = False

    while True:
        # CHANGED - was:  value = hw.read_u16()
        #                 light_on = value > 500
        # Now the calibrated lines decide light or dark (no hard-coded 500).
        light_on = hw.is_lit()   # CHANGED - True if light, False if dark; uses the calibrated line(s)

        if light_on:
            if light_was_on == False:
                off_time = off_reads * morse_code.SAMPLE_MS

                if off_time >= morse_code.DOT_MS * 5:
                    if pattern != "":
                        decoded = decoded + morse_code.decode_pattern(pattern)
                        pattern = ""

                    decoded = decoded + " "

                elif off_time >= morse_code.DOT_MS * 2:
                    if pattern != "":
                        decoded = decoded + morse_code.decode_pattern(pattern)
                        pattern = ""

                off_reads = 0

            on_reads = on_reads + 1

        else:
            if light_was_on == True:
                on_time = on_reads * morse_code.SAMPLE_MS

                if on_time < morse_code.DOT_MS * 2:
                    pattern = pattern + "."
                else:
                    pattern = pattern + "-"

                on_reads = 0

            off_reads = off_reads + 1

            if off_reads * morse_code.SAMPLE_MS >= morse_code.WORD_GAP_MS * 2:
                break

        light_was_on = light_on
        hw.sleep_ms(morse_code.SAMPLE_MS)

    if pattern != "":
        decoded = decoded + morse_code.decode_pattern(pattern)

    return decoded.strip()
# =============================================================================
# THE MORSE CODE STATION  (given - this is how your two functions get used)
# =============================================================================
print("Board:", hw.board_info())
print("Morse station. Choose a mode each round.")

# NEW - remembers whether the user has calibrated yet (False until they pick [c])
calibrated = False

while True:
    mode = input("\n[s]end, [r]eceive or [c]alibrate? (blank to quit) ")   # CHANGED - added [c]alibrate to the menu
    mode = mode.strip().lower()
    if mode == "":
        break

    if mode == "s" or mode == "send":
        message = input("  message to SEND: ")
        message = message.strip().upper()
        if message != "":
            send_message(message)             # <-- your function flashes the LED

    elif mode == "r" or mode == "receive":
        if calibrated == False:                # NEW - receiving needs calibration first
            print("  please calibrate first (type c)")   # NEW - tell the user what to do
        else:                                  # NEW - calibrated, so receive as normal
            message = input("  message being sent to you: ")
            message = message.strip().upper()
            if message != "":
                hw.play(message)                  # fake sensor: make it "see" this message
                decoded = receive()               # <-- your function reads + decodes
                print("  you received:", decoded)

    elif mode == "c" or mode == "calibrate":   # NEW - the user picked calibrate
        calibrate()                            # NEW - run the calibration
        calibrated = True                      # NEW - remember that calibration has been done

    else:
        print("  please type s, r or c")      # CHANGED - the message now lists c too

print("done.")
