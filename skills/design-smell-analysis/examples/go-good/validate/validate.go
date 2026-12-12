package validate

// Rule checks a single documented invariant.
func Rule(amount int) bool {
	return amount >= 0
}
