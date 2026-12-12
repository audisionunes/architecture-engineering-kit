package domain

import "example.org/shop/internal/infrastructure"

func Save(id string) {
    infrastructure.Persist(id)
}
