package domain_test

import (
	"testing"

	"example.org/aek/reference-go/domain"
	"example.org/aek/reference-go/storage"
)

func TestQuoteAndStorage(t *testing.T) {
	cases := []struct {
		price, total int
		returning    bool
	}{
		{1, 1, true},
		{9999, 9999, true},
		{10000, 9000, true},
		{10001, 9001, true},
		{10000, 10000, false},
		{1000000, 900000, true},
	}
	for _, c := range cases {
		quote, err := domain.CreateQuote(c.price, c.returning)
		if err != nil || quote.TotalCents != c.total {
			t.Fatalf("quote(%d,%t) = %+v, %v; expected %d", c.price, c.returning, quote, err, c.total)
		}
	}
	quote, err := domain.CreateQuote(10000, true)
	if err != nil || quote.Receipt != "Total: 9000 cents" {
		t.Fatalf("unexpected receipt: %+v %v", quote, err)
	}
	store := storage.NewMemory()
	store.Save("Q1", quote)
	got, ok := store.Get("Q1")
	if !ok || got != quote {
		t.Fatalf("saved quote: %+v %t", got, ok)
	}
	if _, ok := store.Get("absent"); ok {
		t.Fatal("unknown quote must not be present")
	}
}

func TestInvalidPrices(t *testing.T) {
	for _, price := range []int{-1, 0, 1000001} {
		if _, err := domain.CreateQuote(price, true); err == nil {
			t.Fatalf("price %d must fail", price)
		}
	}
}
