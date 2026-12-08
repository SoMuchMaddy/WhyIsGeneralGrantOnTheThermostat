package edu.uw.tcss305.example;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Test;

/**
 * Unit tests for {@link Temperature}.
 *
 * <p><strong>Example only.</strong> Shows the three kinds of tests the
 * exercise requires: typical cases, boundary cases, and exception cases.
 * Run it once to confirm JUnit 5 works, then delete it along with the
 * {@code example} package.</p>
 *
 * @author TCSS 305
 * @version 1.0
 */
class TemperatureTest {

    /** Allowed error when comparing doubles. */
    private static final double TOLERANCE = 1e-9;

    /** A typical room temperature, rebuilt before every test. */
    private Temperature myRoomTemp;

    /** Creates fresh test fixtures before each test. */
    @BeforeEach
    void setUp() {
        myRoomTemp = new Temperature(20.0);
    }

    // ----- Typical cases -----

    @Test
    @DisplayName("20 C converts to 68 F")
    void testToFahrenheitTypical() {
        assertEquals(68.0, myRoomTemp.toFahrenheit(), TOLERANCE);
    }

    @Test
    @DisplayName("Room temperature is not freezing")
    void testIsFreezingTypical() {
        assertFalse(myRoomTemp.isFreezing());
    }

    // ----- Boundary cases -----

    @Test
    @DisplayName("Exactly absolute zero is allowed")
    void testConstructorAtAbsoluteZero() {
        final Temperature coldest = new Temperature(Temperature.ABSOLUTE_ZERO_C);
        assertEquals(Temperature.ABSOLUTE_ZERO_C, coldest.getCelsius(), TOLERANCE);
    }

    @Test
    @DisplayName("Exactly 0 C counts as freezing")
    void testIsFreezingAtZero() {
        assertTrue(new Temperature(0.0).isFreezing());
    }

    // ----- Exception cases -----

    @Test
    @DisplayName("Below absolute zero throws IllegalArgumentException")
    void testConstructorBelowAbsoluteZeroThrows() {
        assertThrows(IllegalArgumentException.class,
            () -> new Temperature(Temperature.ABSOLUTE_ZERO_C - 0.01));
    }

    @Test
    @DisplayName("NaN throws IllegalArgumentException")
    void testConstructorNaNThrows() {
        assertThrows(IllegalArgumentException.class,
            () -> new Temperature(Double.NaN));
    }
}
