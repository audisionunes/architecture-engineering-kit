package fixture;

class CheckoutFlow {
    int sumPositive(int[] values) {
        int result = 0;
        for (int value : values) {
            if (value <= 0) {
                continue;
            }
            result = Math.addExact(result, value);
        }
        return result;
    }
}
