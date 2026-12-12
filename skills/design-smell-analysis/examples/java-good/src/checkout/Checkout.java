package checkout;

// A cohesive, intentionally sequential checkout operation.
final class Checkout {
    int total(int[] prices, int[] quantities) {
        if (prices.length != quantities.length) throw new IllegalArgumentException();
        int total = 0;
        for (int i = 0; i < prices.length; i++) {
            if (prices[i] < 0 || quantities[i] < 0) throw new IllegalArgumentException();
            total = Math.addExact(total, Math.multiplyExact(prices[i], quantities[i]));
        }
        return total;
    }
}
