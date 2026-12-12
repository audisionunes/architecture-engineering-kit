package orders;

final class OrderSettlement {
    // Consumer view of Billing's published settlement contract.
    interface Billing {
        void settleInvoice(long invoiceId) throws SettlementException;
    }

    static final class SettlementException extends Exception {
        SettlementException(String message) {
            super(message);
        }
    }

    void settle(Billing billing, long invoiceId) throws SettlementException {
        billing.settleInvoice(invoiceId);
    }
}
