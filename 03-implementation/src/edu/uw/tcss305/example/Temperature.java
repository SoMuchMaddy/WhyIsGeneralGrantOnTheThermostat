package edu.uw.tcss305.example;

/**
 * An immutable temperature in degrees Celsius.
 *
 * <p><strong>Example only.</strong> This class shows the style expected in
 * this exercise: private final fields, constructor argument validation,
 * Javadoc, and a meaningful {@code toString()}. Delete the {@code example}
 * package (and its test) once your own classes exist.</p>
 *
 * @author TCSS 305
 * @version 1.0
 */
public final class Temperature {

    /** The lowest physically possible temperature, in degrees Celsius. */
    public static final double ABSOLUTE_ZERO_C = -273.15;

    /** Multiplier used when converting Celsius to Fahrenheit. */
    private static final double F_PER_C = 9.0 / 5.0;

    /** Offset used when converting Celsius to Fahrenheit. */
    private static final double F_OFFSET = 32.0;

    /** This temperature in degrees Celsius. */
    private final double myCelsius;

    /**
     * Creates a temperature.
     *
     * @param theCelsius the temperature in degrees Celsius
     * @throws IllegalArgumentException if theCelsius is NaN or below
     *         absolute zero
     */
    public Temperature(final double theCelsius) {
        if (Double.isNaN(theCelsius) || theCelsius < ABSOLUTE_ZERO_C) {
            throw new IllegalArgumentException(
                "Temperature must be at least " + ABSOLUTE_ZERO_C
                + " C, but was " + theCelsius);
        }
        myCelsius = theCelsius;
    }

    /**
     * Returns this temperature in degrees Celsius.
     *
     * @return the temperature in degrees Celsius
     */
    public double getCelsius() {
        return myCelsius;
    }

    /**
     * Returns this temperature converted to degrees Fahrenheit.
     *
     * @return the temperature in degrees Fahrenheit
     */
    public double toFahrenheit() {
        return myCelsius * F_PER_C + F_OFFSET;
    }

    /**
     * Reports whether water freezes at this temperature.
     *
     * @return true if this temperature is at or below 0 degrees Celsius
     */
    public boolean isFreezing() {
        return myCelsius <= 0.0;
    }

    @Override
    public String toString() {
        return String.format("%.1f C (%.1f F)", myCelsius, toFahrenheit());
    }
}
