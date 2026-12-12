package fixture;

class PaymentService { void run() { new VendorClient().charge(); } } class VendorClient { void charge() {} }
