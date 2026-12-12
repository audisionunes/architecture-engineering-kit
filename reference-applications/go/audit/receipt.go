// Package audit formats legacy receipt text.
package audit

import "fmt"

func Receipt(totalCents int) string {
	return fmt.Sprintf("Total: %d cents", totalCents)
}
