package org.aek.reference.infrastructure;

public final class ReceiptFormatter {
    private ReceiptFormatter() {}

    public static String receipt(int totalCents) {
        return "Total: " + totalCents + " cents";
    }
}
