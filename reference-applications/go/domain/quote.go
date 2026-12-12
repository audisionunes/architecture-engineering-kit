// Package domain contains the legacy quote calculation.
package domain

import (
	"fmt"

	"example.org/aek/reference-go/audit"
)

// Quote is a price in cents and its customer-facing receipt.
type Quote struct {
	TotalCents int
	Receipt    string
}

// CreateQuote applies a 10% discount to returning customers on orders of
// at least 10000 cents. The discount is rounded down to whole cents.
func CreateQuote(priceCents int, returning bool) (Quote, error) {
	if priceCents <= 0 || priceCents > 1000000 {
		return Quote{}, fmt.Errorf("price must be between 1 and 1000000 cents")
	}
	total := priceCents
	if returning && priceCents >= 10000 {
		total -= priceCents / 10
	}
	return Quote{TotalCents: total, Receipt: audit.Receipt(total)}, nil
}
