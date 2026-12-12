package order

import (
    "example.org/refactor/billing"
    "example.org/refactor/marketing"
)

func Complete() {
    billing.Persist()
    marketing.Schedule()
}
