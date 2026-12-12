package orders;

import java.sql.Connection;
import java.sql.SQLException;

final class OrderSettlement {
    void settle(Connection database, long invoiceId) throws SQLException {
        try (var statement = database.prepareStatement(
                "UPDATE billing.invoices SET settled = TRUE WHERE id = ?")) {
            statement.setLong(1, invoiceId);
            statement.executeUpdate();
        }
    }
}
