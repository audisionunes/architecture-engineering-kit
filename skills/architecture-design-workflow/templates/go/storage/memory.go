package storage

import (
	"fmt"

	"example.org/aek/design-title/domain"
)

type Memory struct{ titles map[string]domain.Title }

func NewMemory() *Memory { return &Memory{titles: make(map[string]domain.Title)} }

func (memory *Memory) Save(id string, title domain.Title) error {
	if id == "" || title.String() == "" {
		return fmt.Errorf("ID and valid title required")
	}
	memory.titles[id] = title
	return nil
}

func (memory *Memory) Get(id string) (domain.Title, bool) {
	title, ok := memory.titles[id]
	return title, ok
}
