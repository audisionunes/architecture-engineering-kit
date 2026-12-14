package domain

import (
	"fmt"
	"strings"
)

type Title struct{ value string }

func NewTitle(raw string) (Title, error) {
	value := strings.Trim(raw, " \t\r\n")
	if len(value) < 1 || len(value) > 40 {
		return Title{}, fmt.Errorf("title length must be 1 to 40")
	}
	for _, char := range value {
		if char < 32 || char > 126 {
			return Title{}, fmt.Errorf("title must contain printable ASCII")
		}
	}
	return Title{value: value}, nil
}

func (title Title) String() string { return title.value }
