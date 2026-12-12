// Package storage provides a synthetic in-memory quote store.
package storage

import "example.org/aek/reference-go/domain"

type Memory struct {
	quotes map[string]domain.Quote
}

func NewMemory() *Memory {
	return &Memory{quotes: make(map[string]domain.Quote)}
}

func (m *Memory) Save(id string, quote domain.Quote) {
	m.quotes[id] = quote
}

func (m *Memory) Get(id string) (domain.Quote, bool) {
	value, ok := m.quotes[id]
	return value, ok
}
