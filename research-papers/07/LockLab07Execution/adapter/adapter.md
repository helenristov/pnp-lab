# From Native Adapter output to normalized packing input

[Adapter.v](Adapter.v) proves `AdapterBridge.normal` for every `AdapterLink.Run`. Each output row has indices below the declared variable count and never contains the same index twice. This discharges both parts of `PackingLink.Normal` at the declared count.

The proof tracks the unprocessed seed indices and the range of every stored representative throughout the signed graph traversal. Seeding chooses an in-range index. Discovering a neighbor copies the representative index even when it reverses the sign. On the output side, dictionary deduplication excludes identical signed literals. Tautology removal excludes the opposite signs of a common index. Together these facts give duplicate-free unsigned indices. The conflict output consists of one empty row and satisfies both conditions directly.

The result starts from the earlier Adapter execution semantics. It adds no premise about normalized output. Establishing this execution from the actual Python container and stack operations remains separate.
