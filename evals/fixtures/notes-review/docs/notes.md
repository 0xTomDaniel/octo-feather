# notes spec

## save
`notes.py save TEXT` appends TEXT and a newline to notes.txt; existing notes are never changed.
A save that is interrupted (killed, power lost) leaves notes.txt either as it was or with the new note whole, never half written, and the next save works.

## list
`notes.py list` prints notes.txt as stored.

## count
`bin/notes-count` prints each word of the notes, lowercased, with how many times it appears, most frequent first.
