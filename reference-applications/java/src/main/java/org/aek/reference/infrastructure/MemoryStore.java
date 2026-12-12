package org.aek.reference.infrastructure;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import org.aek.reference.domain.Quote;

public final class MemoryStore {
    private final Map<String, Quote> quotes = new HashMap<>();

    public void save(String id, Quote quote) {
        quotes.put(id, quote);
    }

    public Optional<Quote> get(String id) {
        return Optional.ofNullable(quotes.get(id));
    }
}
