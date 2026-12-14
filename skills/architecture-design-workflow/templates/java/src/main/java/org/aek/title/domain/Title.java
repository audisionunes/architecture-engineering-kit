package org.aek.title.domain;

public record Title(String value) {
    public Title {
        if (value == null) {
            throw new IllegalArgumentException("title required");
        }
        int first = 0;
        int last = value.length();
        while (first < last && isTrimmed(value.charAt(first))) first++;
        while (last > first && isTrimmed(value.charAt(last - 1))) last--;
        value = value.substring(first, last);
        if (value.isEmpty() || value.length() > 40) {
            throw new IllegalArgumentException("title length must be 1 to 40");
        }
        for (int i = 0; i < value.length(); i++) {
            if (value.charAt(i) < 32 || value.charAt(i) > 126) {
                throw new IllegalArgumentException("title must contain printable ASCII");
            }
        }
    }

    private static boolean isTrimmed(char value) {
        return value == ' ' || value == '\t' || value == '\r' || value == '\n';
    }
}
