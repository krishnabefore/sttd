"""Three graded hints for the older practice problems.

Each list goes from a small nudge, to the idea or data structure, to the concrete steps and the
usual pitfall. None of them gives away a full solution.

How it is used
  * problems_seed.py calls apply(PROBLEMS) when it loads, so a fresh database gets these hints.
  * Problems that already have 3 or more hints are never touched.
  * A database that was filled earlier still holds the old hints. Update it once with:
        python problems_hints.py
    It only changes problems that have fewer than 3 hints stored, so it is safe to run again."""
import json

HINTS = {
    'move-zeroes': [
        "Ignore the zeroes for a moment. If you kept only the non-zero numbers, in order, where would each one end up?",
        "Keep a `write` index that marks where the next non-zero element belongs, and scan with a `read` index.",
        "When `a[read]` is non-zero, swap it with `a[write]` and move `write` forward. Everything from `write` onward is then zero, so one pass is enough and no extra array is needed.",
    ],
    'rotate-array': [
        "What happens to the array if you rotate it by exactly N steps? Use that to shrink a huge K.",
        "Take K = K % N first. Then ask which reversals, of the whole array or of parts of it, would put the last K elements at the front.",
        "Reverse the whole array, then reverse the first K elements, then reverse the remaining N - K elements. All in place, so O(N) time and O(1) extra space. Check K = 0.",
    ],
    'longest-consecutive-seq': [
        "Sorting works but costs O(N log N). Which data structure answers 'is x + 1 in the input?' in O(1) on average?",
        "Put every number in a hash set. A number x starts a run only if x - 1 is not in the set. How does that stop you from counting the same run twice?",
        "For each x whose x - 1 is missing, walk x + 1, x + 2, ... while they are in the set, and keep the longest length. Every number is visited at most twice, so it is O(N). N can be 0, and then the answer is 0.",
    ],
    'valid-palindrome': [
        "Decide which characters matter. What should happen to a space, a comma or a capital letter?",
        "Use two pointers, one at each end, and move each one inward past characters that are not letters or digits.",
        "Compare the two characters in lower case. If they differ print NO; if the pointers cross with no mismatch print YES. Read the whole line, spaces included.",
    ],
    'two-sum-sorted': [
        "The array is sorted. If a[0] + a[N-1] is bigger than T, which of those two elements can never be part of the answer?",
        "Put one pointer at each end. The sum tells you which pointer to move: too big means the right one must come down, too small means the left one must go up.",
        "Start with l = 0 and r = N - 1. While a[l] + a[r] is not T, move l right if the sum is too small, otherwise move r left. Print l and r (0-based). One solution is guaranteed, so the loop always ends.",
    ],
    'container-most-water': [
        "The water level is set by the shorter of the two lines. What happens to the width as you pick lines closer together?",
        "Start with the widest container, the first and last lines. To do better you need a taller short side, so decide which line to give up.",
        "Area = min(h[l], h[r]) * (r - l). Move the pointer at the shorter line inward, because moving the taller one cannot raise the minimum while the width shrinks. Track the best area until the pointers meet.",
    ],
    'best-time-stock': [
        "If you decided to sell on day i, which earlier day would you have wanted to buy on?",
        "You do not have to look back over all earlier days. Remember only the lowest price seen so far as you scan left to right.",
        "For each price, update best = max(best, price - lowest) first, then lowest = min(lowest, price). Start best at 0 so a falling market prints 0.",
    ],
    'max-sum-k-window': [
        "Moving the window one step to the right changes only two elements. Which two?",
        "Compute the sum of the first K elements once. After that, each step adds a[i] and removes a[i - K].",
        "Update sum += a[i] - a[i - K] for i from K to N - 1 and track the maximum, including the first window. Values can be negative, so start the maximum from the first window's sum, not from 0.",
    ],
    'longest-unique-substring': [
        "For a window with no repeated character, what makes it invalid when you add the next character?",
        "Use a sliding window [l, r]. Remember where each character was last seen, so you can jump `l` past a repeat instead of shrinking one step at a time.",
        "For each r: if s[r] was last seen at an index >= l, set l = last[s[r]] + 1. Then store last[s[r]] = r and update the best length r - l + 1. An empty line gives 0.",
    ],
    'min-subarray-len': [
        "All the numbers are positive. What happens to a window's sum when you add an element, and when you remove one?",
        "Grow the window on the right until its sum reaches T, then shrink it from the left for as long as it still reaches T.",
        "For each r add a[r]. While cur >= T, record r - l + 1, subtract a[l] and do l += 1. Both pointers only move forward, so it is O(N). If nothing was ever recorded, print 0.",
    ],
    'reverse-words': [
        "What counts as a word here, and what should happen to extra spaces at the start, at the end and between words?",
        "Most languages can split text into words while ignoring repeated spaces. Think about what to do with the list of words before joining it again.",
        "Split on any whitespace (not on a single space), reverse the list and join with exactly one space. Read the whole line, because it contains spaces.",
    ],
    'longest-common-prefix': [
        "The prefix can be no longer than the shortest word. What do you compare, and in what order, to find where the words first disagree?",
        "Compare column by column: take the character at index j of the first string and check it against every other string.",
        "Stop at the first j where some string has ended or has a different character, and print s[0][:j]. If j is 0 print NONE. A shortcut: sort the strings and compare only the first and the last.",
    ],
    'run-length-encoding': [
        "Look at 'aaabcc'. How would you describe it as runs, and what do you need to know to write down one run?",
        "Walk through the string with an index i. At the start of each run, count how many following characters equal s[i].",
        "Append the character and then its count (even when the count is 1), then move i to the first character after the run. Build the answer in a list and join it at the end.",
    ],
    'longest-palindromic-substring': [
        "Every palindrome mirrors around a center. How many possible centers does a string of length n have, counting both odd and even lengths?",
        "For each center, expand outward while the two characters match. Do this for the odd center (i, i) and for the even center (i, i + 1).",
        "Keep the longest span, and replace the best only when a span is strictly longer, so ties keep the earliest start. O(n^2) is fine for n <= 2000. Slice s[start:start + length] at the end.",
    ],
    'next-greater-element': [
        "Scanning to the right for every element is O(N^2). What work is repeated when neighbouring elements look for a greater value?",
        "Keep a stack of positions that have not found their answer yet. Their values decrease from bottom to top. Why?",
        "For each i, while the stack is not empty and the value at its top is smaller than a[i], pop it and set its answer to a[i]. Then push i. Whatever is left on the stack at the end gets -1.",
    ],
    'daily-temperatures': [
        "This is the next greater element again, but the answer is a distance in days rather than a value.",
        "Keep a stack of day indices whose temperatures are still waiting for a warmer day.",
        "When day i is warmer than the day on top of the stack, pop that index idx and set wait[idx] = i - idx. Push i afterwards. Days still on the stack at the end keep 0.",
    ],
    'eval-rpn': [
        "In `3 4 + 2 *`, which operands does each operator work on? Where would you keep the numbers that are waiting for an operator?",
        "Use a stack. Push every number. An operator works on the two most recent numbers.",
        "Pop b first, then a, compute a op b (the order matters for - and /), and push the result. Division must truncate toward zero: in Python use int(a / b), because // floors. Tokens like -3 are numbers, not operators. The answer is the one value left.",
    ],
    'binary-search-basic': [
        "The array is sorted. After comparing T with the middle element, how much of the array can you throw away?",
        "Keep a range [lo, hi] that could still contain T, and look at its middle element each time.",
        "mid = lo + (hi - lo) // 2. If a[mid] == T print mid; if a[mid] < T set lo = mid + 1, otherwise hi = mid - 1. When lo > hi, print -1.",
    ],
    'first-last-position': [
        "With duplicates, an ordinary binary search finds some position of T, not necessarily the first or the last. What question could you ask instead?",
        "Binary search for the first index whose value is >= T (a lower bound). The same search for T + 1 tells you where the block of T ends.",
        "first = lower_bound(T) and stop = lower_bound(T + 1). If first == N or a[first] != T print -1 -1; otherwise print first and stop - 1.",
    ],
    'search-rotated-array': [
        "Cut a rotated array at any middle point. Is there something you can always say about at least one of the two halves?",
        "At every mid, at least one half is sorted. You can tell which one by comparing a[lo] with a[mid].",
        "If a[lo] <= a[mid] the left half is sorted: when a[lo] <= T < a[mid] go left, otherwise go right. If not, the right half is sorted: when a[mid] < T <= a[hi] go right, otherwise go left. Print -1 when the range is empty.",
    ],
    'koko-bananas': [
        "Suppose someone tells you a speed K. How would you compute the hours needed? Then what happens to that number as K grows?",
        "The hours never increase as K increases, so you can binary search on the answer K itself instead of on the array.",
        "At speed K a pile p takes (p + K - 1) // K hours. Search K in [1, max(piles)]: if the total hours are <= H try a smaller K, otherwise a larger one. The answer is the smallest K that works.",
    ],
    'climbing-stairs': [
        "To stand on step n, what could your last move have been, and where were you before each possible move?",
        "That gives ways(n) = ways(n - 1) + ways(n - 2). Check the first two values by hand.",
        "Plain recursion repeats work and is far too slow near N = 45. Loop upward keeping only the last two values, or memoize. ways(1) = 1 and ways(2) = 2.",
    ],
    'generate-parentheses': [
        "When is a string of parentheses valid? Think about the counts of ( and ) in every prefix.",
        "Build the string one character at a time by backtracking, and only add a character if it can still lead to a valid answer.",
        "Track opened and closed. Add ( while opened < N, and add ) while closed < opened. When the length is 2N, print the string. Trying ( before ) produces lexicographic order on its own.",
    ],
    'all-subsets': [
        "Each element is either in a subset or not. How many different combinations of choices does that give?",
        "Backtrack over the sorted elements, deciding for each one whether to include it, so that every subset is generated exactly once.",
        "Sort the numbers, collect all subsets, then sort them by (length, elements). Print the empty subset as EMPTY. Compare numbers, not strings, so -10 comes before 2.",
    ],
    'reverse-linked-list': [
        "Every node points forward. What would you have to change in each node so that it points backward instead?",
        "Walk the list once, keeping three references: the previous node, the current node and the next node.",
        "Save nxt = curr.next, set curr.next = prev, then move prev = curr and curr = nxt. When curr is empty, prev is the new head. Print from prev, or EMPTY when N = 0.",
    ],
    'merge-sorted-lists': [
        "Both lists are already sorted. At each step, where can the smallest remaining value be?",
        "Compare only the two current heads, take the smaller one and move forward in that list. A dummy first node saves you from special-casing the head.",
        "When one list runs out, attach the rest of the other. If both lists are empty print EMPTY. Remember that a list line can be blank when its length is 0.",
    ],
    'middle-of-list': [
        "You cannot index into a linked list, and counting first costs a second pass. Could two pointers moving at different speeds do it in one pass?",
        "Move one pointer one step at a time and another two steps at a time. When the fast one reaches the end, where is the slow one?",
        "Start both at the head. While fast and fast.next exist: slow = slow.next and fast = fast.next.next. Then print from slow onward. For an even N this lands on the second middle node, which is what the problem asks for.",
    ],
    'remove-nth-from-end': [
        "To remove the N-th node from the end in one pass without knowing the length, what fixed gap between two pointers would help?",
        "Start a `fast` pointer N steps ahead of a `slow` pointer, then move both together. When fast reaches the end, slow is in the right place.",
        "Put a dummy node before the head. Advance fast N + 1 steps from the dummy, then move slow and fast together until fast is empty. Now slow.next is the node to remove: set slow.next = slow.next.next. Print from dummy.next, or EMPTY.",
    ],
    'max-depth-binary-tree': [
        "First you have to build the tree from the level-order tokens. What must a queue remember while you read children two at a time?",
        "The depth of a node is 1 plus the larger depth of its two children, and an empty child has depth 0.",
        "Build with a queue: for each node taken from the queue, the next two tokens are its left and right children (null means none). Then count depth with a level-by-level BFS or an explicit stack, because a lopsided tree of 50000 nodes breaks plain recursion. EMPTY gives 0.",
    ],
    'level-order-traversal': [
        "You need to know where one level ends and the next begins. Which structure visits nodes level by level?",
        "Use a queue (BFS). The trick is to treat the nodes that are in the queue right now as one level.",
        "At the start of each round set sz = len(queue), pop exactly sz nodes, collect their values into one line and push their children. Print one line per round. Print EMPTY for an empty tree.",
    ],
    'validate-bst': [
        "Is it enough to check that each node is bigger than its left child and smaller than its right child? Try to build a tree where that passes but the tree is not a BST.",
        "Every node must respect all of its ancestors, not just its parent. Carry an allowed range down as you go.",
        "Check low < val < high for each node, then go left with (low, val) and right with (val, high), starting from (-infinity, +infinity). Equal values are not allowed. Or check that an in-order traversal is strictly increasing. Use an explicit stack for deep trees.",
    ],
    'bst-lca': [
        "In a BST, what does comparing P and Q with the current node tell you about where they are?",
        "If both are smaller than the current node, both are in its left subtree. If both are larger, both are in its right subtree.",
        "Start at the root. If P and Q are both < cur.val go left, if both are > go right, otherwise cur is where they split and is the LCA. A simple loop is enough, there is no need to search the whole tree.",
    ],
    'number-of-islands': [
        "Once you find a land cell, how do you make sure you never count the same island again?",
        "Use flood fill: from an unvisited land cell, visit every land cell connected up, down, left and right.",
        "Scan every cell. When you meet an unvisited 1, add 1 to the count and run a BFS or DFS from it, marking the cells as visited. The grid can be 300 x 300, so use an explicit stack or queue instead of deep recursion.",
    ],
    'connected-components': [
        "If you start exploring from one vertex, which vertices do you reach? How does that relate to a component?",
        "Build an adjacency list and explore with BFS or DFS from a vertex, marking what you reach. Or merge the two ends of every edge in a disjoint set union (DSU).",
        "Loop over vertices 0 to N - 1. Each time you meet an unvisited one, add 1 to the count and flood from it. Isolated vertices count as components. With a DSU, the answer is N minus the number of successful merges.",
    ],
    'course-schedule': [
        "When is it impossible to finish all courses? What does that look like in the graph?",
        "Build a directed graph with an edge b -> a for each pair `a b`. A cycle means NO. Kahn's algorithm can detect one using indegrees.",
        "Count the indegree of each course and queue those with 0. Repeatedly pop a course, lower the indegree of the courses that depend on it, and queue any that reach 0. If you processed all N courses print YES, otherwise NO.",
    ],
    'shortest-path-unweighted': [
        "In a graph where every edge counts the same, which search finds the closest vertices first?",
        "BFS from S visits vertices in order of distance, so the first time you reach a vertex is its shortest distance.",
        "Start with dist = [-1] * N and dist[S] = 0. Pop u, and for each neighbour v with dist[v] == -1 set dist[v] = dist[u] + 1 and push v. Unreachable vertices keep -1. The edges are undirected, so add each one in both directions.",
    ],
    'house-robber': [
        "Think about only the first few houses. When you reach house i, what are your two choices?",
        "Either you rob house i and add it to the best total up to house i - 2, or you skip it and keep the best total up to house i - 1. Take the better one.",
        "best[i] = max(best[i - 1], best[i - 2] + a[i]). You only need the last two values, so two variables are enough. Start both at 0; the answer is the latest value.",
    ],
    'coin-change': [
        "Suppose you already knew the fewest coins for every smaller amount. How could you get the answer for amount a?",
        "Let dp[a] be the fewest coins for amount a, with dp[0] = 0. The last coin used can be any denomination.",
        "For each a from 1 to A and each coin c <= a: dp[a] = min(dp[a], dp[a - c] + 1). Start dp at infinity, not 0, and print -1 if dp[A] is still infinity. A = 0 gives 0.",
    ],
    'longest-increasing-subseq': [
        "A DP where dp[i] is the best length ending at i takes O(N^2). With N up to 50000, how could you speed it up?",
        "Keep an array `tails` where tails[k] is the smallest possible last value of an increasing subsequence of length k + 1. It always stays sorted.",
        "For each x, binary search (bisect_left, because the sequence must be strictly increasing) for the first entry of tails that is >= x. Replace it with x, or append x if there is none. The answer is len(tails).",
    ],
    'knapsack-01': [
        "For each item you have two choices. What do you need to remember about the weight used so far?",
        "Let dp[w] be the best value with total weight at most w, and process the items one at a time.",
        "For each item (wt, val), update w from W down to wt: dp[w] = max(dp[w], dp[w - wt] + val). Going downward makes sure each item is used at most once. The answer is dp[W].",
    ],
    'html-tag-validator': [
        "Tags must close in the reverse of the order they were opened. Which data structure behaves like that?",
        "Use a stack. Opening tags are pushed and a closing tag must match the one on top. The void tags (br, img, hr) never go on the stack.",
        "Strip the < and > and any leading / to get the name. Ignore br, img and hr. For a closing tag, if the stack is empty or its top is a different name, print INVALID. At the end the stack must be empty.",
    ],
    'css-specificity-compare': [
        "Specificity is not one number: an id beats any number of classes. What would you compare instead?",
        "Count three things for each selector: ids (#), classes (.) and tag names. Compare the three counts in that order, as a tuple.",
        "Split the selector on spaces into parts, and each part into pieces that start with #, . or a tag name. A part like div.btn#nav has one tag, one class and one id. Python compares tuples (ids, classes, tags) directly. Print FIRST, SECOND or TIE.",
    ],
    'query-string-parser': [
        "What are the separators here, and what should happen when a key appears twice or has no `=`?",
        "Split on & to get the pairs, then split each pair on the first = only. A dictionary keeps the last value for you.",
        "Use pair.split('=', 1), so a value like a=b=c keeps its second =. A key without = gets the value `empty`. Sort the keys and print `key: value`. An empty input has no pairs, so print NONE.",
    ],
    'rate-limiter-window': [
        "Which earlier requests matter when a new request arrives at time t, and which ones can you forget?",
        "Only accepted requests with a timestamp in (t - W, t] count. Keep them in a queue ordered by time; the old ones leave from the front.",
        "For each t: pop from the front while q[0] <= t - W. If len(q) < K print ALLOW and append t, otherwise print BLOCK and do not append. Each timestamp is added and removed at most once.",
    ],
    'json-path-lookup': [
        "A path like user.profile.name is a list of keys. What can go wrong at each step of following it?",
        "Parse the JSON text, split each path on `.` and walk down one key at a time. Stop with MISSING as soon as the current value is not an object or lacks the key.",
        "At each step check isinstance(cur, dict) and seg in cur, otherwise print MISSING. Look at the examples to see exactly how strings and numbers must be printed; json.dumps gives lowercase true, false and null.",
    ],
    'semver-compare': [
        "Why are 1.01 and 1.001.0 equal? What exactly are you comparing in each part?",
        "Compare numbers, not text. Turn each part into an int, which drops leading zeros, and treat a missing part as 0.",
        "Split both versions on `.`, convert the parts to ints, pad the shorter list with zeros, then compare from the left. The first difference decides between -1 and 1; if there is none, print 0.",
    ],
    'http-route-matcher': [
        "A route and a path are both lists of segments between slashes. When can they possibly match?",
        "They need the same number of segments. A segment written as <name> matches anything and captures it; every other segment must match exactly.",
        "Split both on `/`. Try the routes in the given order and use the first one that matches. Collect name=value for each <name> in pattern order. Print the handler with its params, just the handler if there are none, or 404 if no route matches.",
    ],
    'lru-cache-sim': [
        "On every GET or PUT a key becomes the most recently used. What do you need so that you can find the oldest one quickly?",
        "You need O(1) lookup by key and O(1) reordering. A hash map plus an ordered structure (or Python's OrderedDict) gives you both.",
        "On GET: if the key exists, move_to_end and print its value, otherwise print -1. On PUT: update and move_to_end if the key exists, otherwise insert it; if the size is now above C, popitem(last=False) removes the least recently used key. Updating an existing key also counts as a use.",
    ],
    'token-bucket-limiter': [
        "Between two requests, how many tokens were added? What stops the bucket from growing forever?",
        "Do not simulate every second. Remember the time of the previous request and the number of tokens at that moment.",
        "Before each request: tokens = min(C, tokens + (t - prev_t) * R) and prev_t = t. If tokens >= 1, take one and print 200; otherwise print 429 and take nothing. Start with tokens = C and prev_t = 0.",
    ],
    'minmax-normalizer': [
        "What are the smallest and the largest value used for, and what could go wrong in (x - min) / (max - min)?",
        "Compute the min and the max once, before the loop. If they are equal the denominator is 0, so decide what to print in that case.",
        "If hi == lo, print 0.0000 for every value. Otherwise print (x - lo) / (hi - lo) with 4 decimals, for example f'{v:.4f}'. Join the values with spaces on one line.",
    ],
    'missing-value-imputer': [
        "Which values should be used to compute the replacement, and which should be left out?",
        "Filter out the NA tokens, convert the rest to numbers and sort them. The median depends on whether the count is odd or even.",
        "Odd count: the middle element. Even count: the average of the two middle elements. Replace every NA with it and print all values with 2 decimals, including the ones that were already present.",
    ],
    'moving-average-filter': [
        "Adding up K numbers for every window costs O(N * K). What changes between two neighbouring windows?",
        "Only one element enters and one leaves, so keep a running sum and update it.",
        "Sum the first K values and print sum / K, then for each next i do sum += a[i] - a[i - K]. Print every average with 2 decimals; there are N - K + 1 of them.",
    ],
    'confusion-matrix-f1': [
        "Each position gives a pair (truth, prediction). How many different pairs are there, and what is each one called?",
        "TP is truth 1 and predicted 1, FP is truth 0 and predicted 1, FN is truth 1 and predicted 0, TN is truth 0 and predicted 0. Count all four in one pass.",
        "Precision = TP / (TP + FP), recall = TP / (TP + FN), F1 = 2PR / (P + R). If a denominator is 0, print 0.0000 for that value, and for F1 when P + R is 0. Print with 4 decimals.",
    ],
    'linear-regression-ols': [
        "The best-fit line passes through the point made of the mean of x and the mean of y. How does that help you find b once you know m?",
        "Compute the means of x and of y first. The slope compares how x and y vary together with how x varies on its own.",
        "m = sum((x - mx) * (y - my)) / sum((x - mx) ** 2), then b = my - m * mx and y_q = m * x_q + b. Print all three with 4 decimals. The denominator is never 0 because the x values are not all equal.",
    ],
    'knn-classifier': [
        "What does 'nearest' mean here, and how must equal distances be handled?",
        "Compute the squared distance from the query to every training point and sort by it. You do not need a square root.",
        "Sort by (dist_sq, index) and take the first K labels. Count the votes; among the labels with the highest count choose the smallest label, for example the maximum of (count, -label).",
    ],
    'sigmoid-neuron': [
        "There are two steps: a weighted sum, and a function that squashes a number into (0, 1). What are they?",
        "First compute z = w_1*x_1 + ... + w_D*x_D + b. Then apply 1 / (1 + exp(-z)).",
        "Watch the order of the input lines: the x values are on line 2 and the weights on line 3. Print with 6 decimals. For a very negative z, exp(-z) is huge, so for z < 0 use exp(z) / (1 + exp(z)) instead.",
    ],
    'gradient-descent-1d': [
        "Gradient descent repeats one small update. What is the update rule, and what is the slope of the loss at w?",
        "The derivative of a*w^2 + b*w + c is 2*a*w + b. Each step moves w a little against that slope, scaled by lr.",
        "Repeat `steps` times: grad = 2 * a * w + b, then w = w - lr * grad. Afterwards compute L = a*w*w + b*w + c with the final w. Print both with 6 decimals. Read the numbers as floats and steps as an int.",
    ],
    'softmax-probabilities': [
        "What happens to exp(z) when z is 1000? Think about how to avoid that without changing the final probabilities.",
        "Softmax does not change if you subtract the same number from every logit, so subtract max(z).",
        "m = max(z), e_i = exp(z_i - m), p_i = e_i / sum(e). The loss is log(sum(e)) - (z[y] - m), which stays accurate even when p[y] is tiny. Print the K probabilities on line 1 and the loss on line 2, all with 6 decimals.",
    ],
}


def apply(problems):
    """Give a problem these hints when it has fewer than 3. Returns how many problems changed."""
    changed = 0
    for p in problems:
        new = HINTS.get(p.get('slug'))
        if new and len(p.get('hints', [])) < 3:
            p['hints'] = list(new)
            changed += 1
    return changed


def sync(query=None):
    """Update a database that was filled earlier. Only problems with fewer than 3 stored hints change."""
    if query is None:
        from db import query
    changed = 0
    for row in query('SELECT slug, hints_json FROM problems'):
        new = HINTS.get(row['slug'])
        if new and len(json.loads(row['hints_json'])) < 3:
            query('UPDATE problems SET hints_json=%s WHERE slug=%s', (json.dumps(new), row['slug']), commit=True)
            changed += 1
    return changed


if __name__ == '__main__':
    print(f'Hints updated for {sync()} problem(s).')
