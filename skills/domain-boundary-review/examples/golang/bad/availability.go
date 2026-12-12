package orders

import (
	"context"
	"database/sql"
)

func availability(ctx context.Context, database *sql.DB, sku string) (int, error) {
	var quantity int
	err := database.QueryRowContext(ctx,
		"SELECT on_hand FROM inventory.stock WHERE sku = ?", sku).Scan(&quantity)
	return quantity, err
}
