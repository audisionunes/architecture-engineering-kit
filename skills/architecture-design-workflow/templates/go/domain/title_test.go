package domain_test

import (
	"strings"
	"testing"

	"example.org/aek/design-title/domain"
	"example.org/aek/design-title/storage"
)

func TestTitleAndStorage(t *testing.T) {
	title, err := domain.NewTitle("  Hello  ")
	if err != nil || title.String() != "Hello" {
		t.Fatalf("unexpected title: %v %v", title, err)
	}
	store := storage.NewMemory()
	if err := store.Save("T1", title); err != nil {
		t.Fatal(err)
	}
	got, found := store.Get("T1")
	if !found || got.String() != "Hello" {
		t.Fatalf("unexpected stored title: %v %t", got, found)
	}
	if _, found := store.Get("missing"); found {
		t.Fatal("missing ID must not be present")
	}
}

func TestInvalidTitles(t *testing.T) {
	for _, raw := range []string{"", "  ", strings.Repeat("x", 41), "café", "a\x00b"} {
		if _, err := domain.NewTitle(raw); err == nil {
			t.Fatalf("expected invalid title %q", raw)
		}
	}
	if _, err := domain.NewTitle(strings.Repeat("x", 40)); err != nil {
		t.Fatal(err)
	}
}
