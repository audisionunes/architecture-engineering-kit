package example.domain;

import example.infrastructure.OrderStore;

public class Order {
    public void save(OrderStore store) {
        store.persist(this);
    }
}
