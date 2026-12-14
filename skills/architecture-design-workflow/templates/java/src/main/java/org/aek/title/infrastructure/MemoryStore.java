package org.aek.title.infrastructure;

import java.util.HashMap;
import java.util.Map;
import java.util.Optional;
import org.aek.title.domain.Title;

public final class MemoryStore {
    private final Map<String, Title> values = new HashMap<>();

    public void save(String id, Title title) {
        if (id == null || id.isEmpty() || title == null) {
            throw new IllegalArgumentException("ID and title required");
        }
        values.put(id, title);
    }

    public Optional<Title> get(String id) {
        return Optional.ofNullable(values.get(id));
    }
}
