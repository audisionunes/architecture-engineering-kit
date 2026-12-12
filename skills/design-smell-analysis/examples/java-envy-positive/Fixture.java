package fixture;

interface Order {
    int price();
    int quantity();
    int discount();
}

class PriceCalculator {
    int total(Order order) {
        return order.price() * order.quantity() - order.discount();
    }
}
