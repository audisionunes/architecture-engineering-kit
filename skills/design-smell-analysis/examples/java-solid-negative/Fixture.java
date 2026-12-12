package fixture;

class PaymentService { void run(PaymentGateway g) { g.charge(); } } interface PaymentGateway { void charge(); }
