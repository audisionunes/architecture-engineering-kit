package org.aek.reference.domain;

import org.aek.reference.infrastructure.ReceiptFormatter;

public final class QuoteService {
    public Quote createQuote(int priceCents, boolean returning) {
        if (priceCents <= 0 || priceCents > 1_000_000) {
            throw new IllegalArgumentException("price must be between 1 and 1000000 cents");
        }
        int total = returning && priceCents >= 10_000
                ? priceCents - priceCents / 10 : priceCents;
        return new Quote(total, ReceiptFormatter.receipt(total));
    }
}
