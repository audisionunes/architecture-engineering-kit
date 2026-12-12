package checkout

import (
	"example.org/bad/billing"
	"example.org/bad/marketing"
)

// Complete joins billing persistence and unrelated campaign scheduling.
func Complete() {
	billing.Persist()
	marketing.Schedule()
}
