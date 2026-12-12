package fixture;

interface Order {
    int total();
}

class PriceCalculator {
    int total(Order order) {
        return order.total();
    }
}
