package org.aek.title;

import org.aek.title.domain.Title;
import org.aek.title.infrastructure.MemoryStore;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

class TitleTest {
    @Test
    void normalizesAndStores() {
        Title title = new Title("  Hello  ");
        assertEquals("Hello", title.value());
        MemoryStore store = new MemoryStore();
        store.save("T1", title);
        assertEquals(title, store.get("T1").orElseThrow());
        assertTrue(store.get("missing").isEmpty());
    }

    @Test
    void rejectsInvalidTitles() {
        for (String value : new String[]{"", "  ", "x".repeat(41), "café", "a" + (char) 0 + "b"}) {
            assertThrows(IllegalArgumentException.class, () -> new Title(value));
        }
        assertEquals(40, new Title("x".repeat(40)).value().length());
    }
}
