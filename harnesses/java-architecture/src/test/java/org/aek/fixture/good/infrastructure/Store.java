package org.aek.fixture.good.infrastructure;

import org.aek.fixture.good.domain.Order;

public class Store {
    public int save(Order order) { return order.amount(); }
}
