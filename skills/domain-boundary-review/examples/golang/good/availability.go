package orders

import "context"

// Inventory is the consumer view of the published inventory contract.
type Inventory interface {
	AvailableToPromise(ctx context.Context, sku string) (int, error)
}

func availability(ctx context.Context, inventory Inventory, sku string) (int, error) {
	return inventory.AvailableToPromise(ctx, sku)
}
