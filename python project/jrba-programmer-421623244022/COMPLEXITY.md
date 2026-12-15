# Algorithm Complexity

Let `n` be the number of input items, `d` the number of distinct repeated IDs, `V` the number of towns, `E` the number of roads, and `k` the requested result count.

| Function | Time | Extra space | Reason |
|---|---:|---:|---|
| `binary_search` | O(log n) | O(1) | Each comparison removes about half of the remaining search range. |
| `merge_sort` | O(n log n) | O(n) | There are log n split levels, and merging all items at each level takes O(n). |
| `find_duplicates` | O(n + d log d) average | O(n) | A set finds repeats in an average O(n) scan; sorting the `d` repeated IDs is needed for the required A-Z result. |
| `top_k_heaviest` | O(n + k log n) | O(n) | Heap construction is O(n), then each of k results is removed in O(log n); k is limited to n. |
| `shortest_route` | O((V + E) log V) | O(V + E) | Dijkstra's heap processes towns and road relaxations with logarithmic priority-queue updates. |

The assessment asks for `find_duplicates` to be O(n) while also requiring its output to be sorted. For unrestricted IDs, those requirements conflict: comparison-based sorting can take O(d log d). The implementation keeps the average-linear set scan and accounts for the required output ordering in its full complexity above.
