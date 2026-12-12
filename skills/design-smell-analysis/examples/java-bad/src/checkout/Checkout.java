package checkout;

import billing.InvoiceWriter;
import notifications.Mailer;

final class Checkout {
    void complete(InvoiceWriter billing, Mailer mailer) {
        billing.persistInvoice();
        mailer.sendMarketingCampaign();
    }
}
