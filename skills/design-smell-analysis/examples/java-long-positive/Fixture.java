package fixture;

class CheckoutFlow {
    void run() {
        validateAddress();
        validateInventory();
        calculateTax();
        calculateDiscount();
        persistOrder();
        persistInvoice();
        sendReceipt();
        notifyMarketing();
    }

    void validateAddress() {}
    void validateInventory() {}
    void calculateTax() {}
    void calculateDiscount() {}
    void persistOrder() {}
    void persistInvoice() {}
    void sendReceipt() {}
    void notifyMarketing() {}
}
