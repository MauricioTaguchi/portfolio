# Retrying a restore request

In this Python example, a restore creates revision 3. A second edit creates revision 4. Repeating the restore with the same key and arguments returns the receipt for revision 3 and leaves revision 4 in place.

## Run the example

Use Python 3.11 or later in this directory. The code uses only the standard library.

```sh
python -B -m unittest -v
python -B revision_demo.py
```

The eight tests cover revision numbers, repeated requests, conflicting keys, stale versions, invalid targets, empty keys and content hashes. The demonstration prints this line.

```text
Restored original content as revision 3; replay kept head at revision 4.
```

## Change the key

In a copy of the script, change `restore-001` to `restore-002` only on the line beginning with `replay =`. The model now sees a new request that expected revision 2. It raises `Conflict` because the current revision is 4.

The model keeps its data in memory and runs one operation at a time. Closing the process discards its history. For the application design, see [DataFlow operation receipts](https://github.com/MauricioTaguchi/data-analytics-platform/blob/main/docs/AUDIT_RECEIPTS.md).
