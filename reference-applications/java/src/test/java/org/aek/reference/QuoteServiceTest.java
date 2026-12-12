package org.aek.reference;

import org.aek.reference.domain.Quote;
import org.aek.reference.domain.QuoteService;
import org.aek.reference.infrastructure.MemoryStore;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class QuoteServiceTest {
    @Test
    void calculatesPricesAndStoresQuotes() {
        QuoteService service = new QuoteService();
        assertEquals(1, service.createQuote(1, true).totalCents());
        assertEquals(9999, service.createQuote(9999, true).totalCents());
        assertEquals(9000, service.createQuote(10000, true).totalCents());
        assertEquals(9001, service.createQuote(10001, true).totalCents());
        assertEquals(10000, service.createQuote(10000, false).totalCents());
        assertEquals(900000, service.createQuote(1000000, true).totalCents());
        Quote quote = service.createQuote(10000, true);
        assertEquals("Total: 9000 cents", quote.receipt());
        MemoryStore store = new MemoryStore();
        store.save("Q1", quote);
        assertEquals(quote, store.get("Q1").orElseThrow());
        assertTrue(store.get("absent").isEmpty());
    }

    @Test
    void rejectsInvalidPrices() {
        QuoteService service = new QuoteService();
        for (int price : new int[]{-1, 0, 1_000_001}) {
            assertThrows(IllegalArgumentException.class, () -> service.createQuote(price, true));
        }
    }
}
