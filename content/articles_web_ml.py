"""Web Development (3 topics) and Machine Learning (3 topics) articles and quizzes."""

TOPICS_WEB_ML = [
    # ================================================================ Web Development
    {
        'subject_slug': 'web-development',
        'slug': 'html-css-dom',
        'name': 'HTML, CSS & DOM Parsing',
        'summary': 'Semantic HTML structure, CSS box model, selector specificity, and Flexbox/Grid layouts.',
        'difficulty': 'Beginner',
        'sequence_order': 1,
        'est_hours': 4,
        'article': {
            'title': 'HTML Document Structure, CSS Box Model & Specificity',
            'reading_minutes': 8,
            'overview': (
                'Browsers parse HTML into a DOM tree and apply CSS rules using cascade and specificity rules. '
                'Understanding tag nesting, the box model, and specificity prevents layout and styling bugs.'
            ),
            'body_markdown': """## The DOM Tree & Balanced Tags

HTML documents form a tree of nested elements (`<html>` -> `<body>` -> `<main>`). Just like balanced parentheses, every opening tag `<section>` must close in LIFO order (`</section>`), except void tags such as `<img>`, `<br>`, `<hr>`, and `<input>`.

## The CSS Box Model

From inside out:
1. **Content**: text or image inside the element.
2. **Padding**: space between content and border.
3. **Border**: edge around the padding.
4. **Margin**: outer spacing separating neighboring boxes.

> [!TIP]
> Setting `* { box-sizing: border-box; }` makes `width` include padding and border, preventing unexpected horizontal overflow.

## CSS Selector Specificity `(A, B, C)`

When two rules target the same element, the browser picks the highest specificity tuple:
- **A**: count of `#id` selectors
- **B**: count of `.class`, `[attr]`, and `:pseudo-class` selectors
- **C**: count of element (`div`, `p`) and `::pseudo-element` selectors

Compare lexicographically: `(1, 0, 0)` beats `(0, 5, 3)`.
""",
            'complexity': [
                {'op': 'HTML tag matching (stack)', 'time': 'O(N)', 'space': 'O(depth)'},
                {'op': 'Selector specificity comparison', 'time': 'O(tokens)', 'space': 'O(1)'},
            ],
            'code_examples': {
                'Python': '# Compare CSS specificity tuples (ids, classes, elements)\ndef specificity(selector: str) -> tuple:\n    a = selector.count("#")\n    b = selector.count(".") + selector.count("[")\n    return (a, b)\n',
                'C++': '// Tuple comparison compares ids first, then classes, then tags\ntuple<int,int,int> specificity(int ids, int classes, int tags) {\n    return {ids, classes, tags};\n}\n',
                'Java': '// Compare (a1,b1,c1) vs (a2,b2,c2) lexicographically\nstatic int cmpSpec(int[] x, int[] y) {\n    for (int i = 0; i < 3; i++) if (x[i] != y[i]) return Integer.compare(x[i], y[i]);\n    return 0;\n}\n',
                'JavaScript': 'function cmpSpec(a, b) {\n  for (let i = 0; i < 3; i++) if (a[i] !== b[i]) return a[i] - b[i];\n  return 0;\n}\n',
            },
            'key_takeaways': [
                'Use semantic tags (<header>, <main>, <nav>, <article>) for accessibility and SEO.',
                'Specificity compares (#id, .class/attr, tag) left-to-right, never as a base-10 sum.',
                'Use Flexbox for 1D rows/columns and CSS Grid for 2D layouts.',
            ],
        },
        'quiz': [
            ('From the inside out, what is the correct order of the CSS box model?',
             ['margin, border, padding, content', 'content, padding, border, margin',
              'content, margin, padding, border', 'padding, content, margin, border'], 'b',
             'Padding wraps content, border wraps padding, and margin creates outer spacing.'),
            ('Which CSS selector has the highest specificity?',
             ['div.card.active p', '#header nav a', '.btn.btn-primary:hover', 'main section ul li a'], 'b',
             '#header contributes 1 to the ID column (1, 0, 2), beating any number of classes or tags.'),
            ('What does `box-sizing: border-box` include inside an element’s declared `width`?',
             ['Content only', 'Content + padding + border', 'Content + margin', 'Border + margin'], 'b',
             'border-box includes padding and border inside width/height while margin remains outside.'),
        ],
    },
    {
        'subject_slug': 'web-development',
        'slug': 'javascript-async-state',
        'name': 'JavaScript Fundamentals & Async Patterns',
        'summary': 'Closures, event loop, immutability, debouncing/rate-limiting, and URL/JSON state.',
        'difficulty': 'Intermediate',
        'sequence_order': 2,
        'est_hours': 6,
        'article': {
            'title': 'JavaScript State, Closures & Event Loop Patterns',
            'reading_minutes': 9,
            'overview': (
                'Modern web frontends rely on closures, non-blocking async execution, and predictable state updates '
                'to keep UIs responsive under rapid user input and network latency.'
            ),
            'body_markdown': """## Lexical Scope & Closures

A **closure** is a function bundled together with its surrounding lexical environment. Even after the outer function returns, the inner function retains access to the outer variables—powering private state, memoization, and rate limiters.

## Event Loop: Microtasks vs Macrotasks

JavaScript runs on a single main thread:
1. Run the synchronous **Call Stack** until empty.
2. Drain **all** Microtasks (`Promise.then`, `queueMicrotask`).
3. Run **one** Macrotask (`setTimeout`, DOM click, network callback), then repeat.

## Rate Limiting & Sliding Window Logs

To protect an API or debounce search input (`max K requests per W milliseconds`), keep a FIFO queue of accepted timestamps:
1. Evict timestamps `<= now - W` from the front.
2. If `len(queue) < K`, accept the request and push `now`; otherwise reject with `429 Too Many Requests`.

> [!NOTE]
> Always use `const` by default and `let` when reassigning; avoid `var` because function-scoping causes subtle loop closure bugs.
""",
            'complexity': [
                {'op': 'Sliding-window rate limiter check', 'time': 'O(1) amortized', 'space': 'O(K)'},
                {'op': 'JSON dot-path traversal (depth D)', 'time': 'O(D)', 'space': 'O(1)'},
            ],
            'code_examples': {
                'Python': 'from collections import deque\n\ndef allow_requests(timestamps, limit, window):\n    q, out = deque(), []\n    for t in timestamps:\n        while q and q[0] <= t - window:\n            q.popleft()\n        if len(q) < limit:\n            q.append(t); out.append("ALLOW")\n        else:\n            out.append("BLOCK")\n    return out\n',
                'C++': 'vector<string> allowRequests(const vector<long long>& ts, int limit, long long win) {\n    deque<long long> q; vector<string> out;\n    for (long long t : ts) {\n        while (!q.empty() && q.front() <= t - win) q.pop_front();\n        if ((int)q.size() < limit) { q.push_back(t); out.push_back("ALLOW"); }\n        else out.push_back("BLOCK");\n    }\n    return out;\n}\n',
                'Java': 'static List<String> allowRequests(long[] ts, int limit, long win) {\n    Deque<Long> q = new ArrayDeque<>(); List<String> out = new ArrayList<>();\n    for (long t : ts) {\n        while (!q.isEmpty() && q.peekFirst() <= t - win) q.pollFirst();\n        if (q.size() < limit) { q.addLast(t); out.add("ALLOW"); }\n        else out.add("BLOCK");\n    }\n    return out;\n}\n',
                'JavaScript': 'function allowRequests(ts, limit, win) {\n  const q = [], out = []; let head = 0;\n  for (const t of ts) {\n    while (head < q.length && q[head] <= t - win) head++;\n    if (q.length - head < limit) { q.push(t); out.push("ALLOW"); }\n    else out.push("BLOCK");\n  }\n  return out;\n}\n',
            },
            'key_takeaways': [
                'Microtasks (Promises) always execute before the next macrotask (setTimeout).',
                'Sliding-window timestamp queues enforce rate limits in O(1) amortized time per event.',
                'Use URLSearchParams / structured parsing instead of fragile string splitting for query strings.',
            ],
        },
        'quiz': [
            ('In JavaScript, which queue drains completely right after synchronous code finishes and before the next setTimeout?',
             ['Macrotask queue', 'Microtask queue (Promises)', 'Render queue', 'Worker pool'], 'b',
             'The event loop drains the entire microtask queue after each synchronous turn before picking the next macrotask.'),
            ('What does `typeof null` return in JavaScript?',
             ['"null"', '"undefined"', '"object"', '"boolean"'], 'c',
             'Due to a historic quirk in JS, typeof null evaluates to "object".'),
            ('Which data structure gives O(1) amortized eviction of expired timestamps in a sliding-window rate limiter?',
             ['Binary tree', 'FIFO Queue / Deque', 'Priority heap', 'Unordered set'], 'b',
             'Because timestamps arrive in non-decreasing order, oldest timestamps are always at the front of a queue.'),
        ],
    },
    {
        'subject_slug': 'web-development',
        'slug': 'backend-http-flask',
        'name': 'Backend Engineering with HTTP & Flask',
        'summary': 'REST routing, HTTP status codes, parameterized SQL, and LRU response caching.',
        'difficulty': 'Intermediate',
        'sequence_order': 3,
        'est_hours': 6,
        'article': {
            'title': 'HTTP Lifecycle, REST Routing, Security & Caching',
            'reading_minutes': 9,
            'overview': (
                'Backend servers translate incoming HTTP requests into validated queries and structured responses. '
                'Clean route matching, safe SQL parameterization, and caching are core backend skills.'
            ),
            'body_markdown': """## HTTP Methods & Status Codes

| Code | Meaning | Typical Use |
|---|---|---|
| `200 OK` | Request succeeded | Successful GET / API response |
| `201 Created` | Resource created | Successful POST creating an item |
| `400 Bad Request` | Invalid client payload | Missing or malformed JSON fields |
| `404 Not Found` | Resource missing | Unknown problem slug or plan ID |
| `429 Too Many Requests` | Rate limit hit | Client exceeded per-minute quota |

## Parameterized SQL (Preventing SQL Injection)

> [!CAUTION]
> Never format user input directly into SQL strings (`f"SELECT * FROM users WHERE name='{name}'"`). Always pass bind parameters (`query("SELECT ... WHERE name=%s", (name,))`) so the driver treats input strictly as data.

## LRU Cache for Hot Backend Reads

An **LRU (Least Recently Used) Cache** keeps up to `capacity` items with `O(1)` `get` and `put` using a **Hash Map + Doubly Linked List** (or Python's `OrderedDict` with `move_to_end`).
""",
            'complexity': [
                {'op': 'LRU Cache get / put', 'time': 'O(1)', 'space': 'O(capacity)'},
                {'op': 'URL route segment matching', 'time': 'O(segments)', 'space': 'O(1)'},
            ],
            'code_examples': {
                'Python': 'from collections import OrderedDict\n\nclass LRUCache:\n    def __init__(self, cap):\n        self.cap = cap\n        self.cache = OrderedDict()\n    def get(self, k):\n        if k not in self.cache: return -1\n        self.cache.move_to_end(k)\n        return self.cache[k]\n    def put(self, k, v):\n        if k in self.cache: self.cache.move_to_end(k)\n        self.cache[k] = v\n        if len(self.cache) > self.cap: self.cache.popitem(last=False)\n',
                'C++': '// Combine unordered_map<int, list<pair<int,int>>::iterator> + std::list\n// splice() moves accessed node to front in O(1).\n',
                'Java': '// Extend LinkedHashMap(cap, 0.75f, true) and override removeEldestEntry\n',
                'JavaScript': '// JS Map preserves insertion order: delete(k) then set(k, v) moves k to MRU!\nfunction lruGet(map, k) {\n  if (!map.has(k)) return -1;\n  const v = map.get(k); map.delete(k); map.set(k, v); return v;\n}\n',
            },
            'key_takeaways': [
                'Use parameterized SQL placeholders (%s or ?) for every dynamic query value.',
                'Return accurate HTTP status codes (400, 404, 429) so frontends can handle errors cleanly.',
                'Combine a hash map with an ordered list to build an O(1) LRU cache.',
            ],
        },
        'quiz': [
            ('Which HTTP status code should a backend return when a client exceeds its rate limit?',
             ['400', '403', '404', '429'], 'd',
             '429 Too Many Requests explicitly signals rate-limit throttling.'),
            ('Why do parameterized queries prevent SQL injection?',
             ['They encrypt the database', 'They send SQL structure and user data separately so input cannot alter query syntax', 'They compress strings', 'They run client-side'], 'b',
             'Bind parameters are never parsed as SQL commands.'),
            ('Which two data structures combine to implement an O(1) LRU Cache?',
             ['Stack and Queue', 'Hash Map and Doubly Linked List', 'Heap and Trie', 'Array and BST'], 'b',
             'The hash map gives O(1) lookup while the doubly linked list gives O(1) move-to-front and tail eviction.'),
        ],
    },

    # ================================================================ Machine Learning
    {
        'subject_slug': 'machine-learning',
        'slug': 'python-data-wrangling',
        'name': 'Data Wrangling & Numerical Computing',
        'summary': 'Feature scaling (Min-Max, Z-Score), missing-value imputation, and rolling statistics.',
        'difficulty': 'Beginner',
        'sequence_order': 1,
        'est_hours': 5,
        'article': {
            'title': 'Data Cleaning, Feature Scaling & Numerical Preprocessing',
            'reading_minutes': 8,
            'overview': (
                'Real-world datasets arrive with missing fields, differing units, and noise. '
                'Clean preprocessing often impacts model accuracy more than swapping model architectures.'
            ),
            'body_markdown': """## Handling Missing Values (Imputation)

- **Mean imputation**: good for roughly symmetric numeric features.
- **Median imputation**: preferred when outliers would skew the mean.

> [!IMPORTANT]
> Always compute imputation statistics (`mean`, `std`, `min`, `max`) on the **training split only**, then apply those exact parameters to validation/test data to avoid data leakage!

## Feature Scaling Formulas

1. **Min-Max Normalization** (maps to `[0, 1]`):
   `x_scaled = (x - min_x) / (max_x - min_x)` (if `max_x == min_x`, output `0`).
2. **Z-Score Standardization** (zero mean, unit variance):
   `z = (x - mean) / std` (if `std == 0`, output `0`).

Distance-based models (KNN, SVM, K-Means) and gradient-descent models converge far faster when features are scaled!
""",
            'complexity': [
                {'op': 'Min-Max / Z-Score scaling', 'time': 'O(N)', 'space': 'O(N)'},
                {'op': 'Rolling moving average', 'time': 'O(N)', 'space': 'O(1) aux'},
            ],
            'code_examples': {
                'Python': 'def min_max_scale(xs):\n    lo, hi = min(xs), max(xs)\n    if hi == lo:\n        return [0.0] * len(xs)\n    return [(x - lo) / (hi - lo) for x in xs]\n',
                'C++': 'vector<double> minMaxScale(const vector<double>& xs) {\n    auto [mn, mx] = minmax_element(xs.begin(), xs.end());\n    double span = *mx - *mn;\n    vector<double> out(xs.size(), 0.0);\n    if (span > 0) for (size_t i = 0; i < xs.size(); ++i) out[i] = (xs[i] - *mn) / span;\n    return out;\n}\n',
                'Java': 'static double[] minMaxScale(double[] xs) {\n    double lo = xs[0], hi = xs[0];\n    for (double x : xs) { lo = Math.min(lo, x); hi = Math.max(hi, x); }\n    double[] out = new double[xs.length];\n    if (hi == lo) return out;\n    for (int i = 0; i < xs.length; i++) out[i] = (xs[i] - lo) / (hi - lo);\n    return out;\n}\n',
                'JavaScript': 'function minMaxScale(xs) {\n  const lo = Math.min(...xs), hi = Math.max(...xs), span = hi - lo;\n  return xs.map(x => (span === 0 ? 0 : (x - lo) / span));\n}\n',
            },
            'key_takeaways': [
                'Fit scalers/imputers only on training data to prevent test-set leakage.',
                'Handle zero-variance columns (max == min or std == 0) explicitly to avoid division by zero.',
                'Use median instead of mean when data has heavy outliers.',
            ],
        },
        'quiz': [
            ('Why must feature scaling parameters (mean, std) be computed using only the training set?',
             ['To speed up Python', 'To prevent data leakage from the test set into training', 'Because test sets have no mean', 'To reduce dataset size'], 'b',
             'Using test statistics leaks distribution information from unseen evaluation data.'),
            ('Which imputation strategy is more robust when a column contains extreme outliers?',
             ['Mean', 'Median', 'Maximum', 'Zero'], 'b',
             'The median ignores extreme magnitudes and reflects the central tendency.'),
            ('If all values in a feature column are identical (std = 0), what should Z-score standardization return?',
             ['NaN', 'Infinity', '0.0', '1.0'], 'c',
             'Every value equals the mean, so centered values are 0 without dividing by 0.'),
        ],
    },
    {
        'subject_slug': 'machine-learning',
        'slug': 'supervised-learning-metrics',
        'name': 'Regression, Classification & Evaluation Metrics',
        'summary': 'Ordinary Least Squares regression, KNN classification, confusion matrix, and F1 score.',
        'difficulty': 'Intermediate',
        'sequence_order': 2,
        'est_hours': 6,
        'article': {
            'title': 'Supervised Learning: Regression, KNN & Classification Metrics',
            'reading_minutes': 10,
            'overview': (
                'Supervised models learn a mapping from features X to labels y. Choosing the right evaluation metric '
                'is critical—especially on imbalanced datasets where raw accuracy is misleading.'
            ),
            'body_markdown': """## Simple Linear Regression (OLS)

Fit `y_hat = m * x + b` minimizing squared error `sum((y - y_hat)^2)`:
- Slope: `m = sum((x_i - mean_x)(y_i - mean_y)) / sum((x_i - mean_x)^2)`
- Intercept: `b = mean_y - m * mean_x`

## K-Nearest Neighbors (KNN)

A non-parametric classifier: compute Euclidean distance from a query point `q` to every training point, sort or select the `K` closest neighbors, and predict the **majority label** (break ties deterministically, e.g., smallest label or closest neighbor).

## Confusion Matrix, Precision, Recall & F1

For binary labels `1` (positive) and `0` (negative):
- **Precision** = `TP / (TP + FP)` — of predicted positives, how many are truly positive?
- **Recall** = `TP / (TP + FN)` — of actual positives, how many did we catch?
- **F1 Score** = `2 * Precision * Recall / (Precision + Recall)` — harmonic mean balancing both.

> [!WARNING]
> If 99% of emails are non-spam, a broken classifier that always predicts "not spam" gets 99% accuracy but **0% recall and 0.0 F1**!
""",
            'complexity': [
                {'op': '1D OLS linear regression fit', 'time': 'O(N)', 'space': 'O(1)'},
                {'op': 'KNN single query (N samples, D dims)', 'time': 'O(N * D + N log N)', 'space': 'O(N)'},
                {'op': 'Precision / Recall / F1 computation', 'time': 'O(N)', 'space': 'O(1)'},
            ],
            'code_examples': {
                'Python': 'def f1_score(y_true, y_pred):\n    tp = sum(t == 1 and p == 1 for t, p in zip(y_true, y_pred))\n    fp = sum(t == 0 and p == 1 for t, p in zip(y_true, y_pred))\n    fn = sum(t == 1 and p == 0 for t, p in zip(y_true, y_pred))\n    if tp == 0: return 0.0\n    prec, rec = tp / (tp + fp), tp / (tp + fn)\n    return 2 * prec * rec / (prec + rec)\n',
                'C++': 'double f1Score(int tp, int fp, int fn) {\n    if (tp == 0) return 0.0;\n    double p = (double)tp / (tp + fp), r = (double)tp / (tp + fn);\n    return 2.0 * p * r / (p + r);\n}\n',
                'Java': 'static double f1Score(int tp, int fp, int fn) {\n    if (tp == 0) return 0.0;\n    double p = (double) tp / (tp + fp), r = (double) tp / (tp + fn);\n    return 2.0 * p * r / (p + r);\n}\n',
                'JavaScript': 'function f1Score(tp, fp, fn) {\n  if (tp === 0) return 0;\n  const p = tp / (tp + fp), r = tp / (tp + fn);\n  return (2 * p * r) / (p + r);\n}\n',
            },
            'key_takeaways': [
                'Use RMSE/MAE/R^2 for continuous regression and Precision/Recall/F1 for imbalanced classification.',
                'Always evaluate on a held-out test split, never on training error alone.',
                'Feature scaling is essential before computing Euclidean distances in KNN.',
            ],
        },
        'quiz': [
            ('Which metric is best when false negatives are very costly (e.g., disease screening)?',
             ['Recall', 'R-squared', 'Mean Squared Error', 'Specificity only'], 'a',
             'Recall = TP / (TP + FN) measures how many actual positive cases the model catches.'),
            ('Why is accuracy misleading on a dataset where 98% of samples belong to class 0?',
             ['Accuracy is always O(N^2)', 'A trivial model predicting class 0 for everything achieves 98% accuracy while missing all positives', 'Accuracy only works for regression', 'Accuracy ignores true positives'], 'b',
             'On skewed classes, high accuracy can hide 0% recall on the minority class.'),
            ('In 1D Ordinary Least Squares regression, what quantity is minimized?',
             ['Sum of absolute errors', 'Sum of squared vertical residuals', 'Maximum residual', 'Number of misclassifications'], 'b',
             'OLS chooses slope m and intercept b to minimize sum((y_i - (m*x_i + b))^2).'),
        ],
    },
    {
        'subject_slug': 'machine-learning',
        'slug': 'neural-networks-optimization',
        'name': 'Neural Networks & Gradient Descent',
        'summary': 'Perceptrons, sigmoid/ReLU activations, softmax cross-entropy, and gradient descent.',
        'difficulty': 'Advanced',
        'sequence_order': 3,
        'est_hours': 7,
        'article': {
            'title': 'Neural Networks, Activations & Gradient Descent',
            'reading_minutes': 10,
            'overview': (
                'Neural networks stack linear projections (`w · x + b`) with non-linear activation functions '
                'and update weights iteratively using gradients computed by backpropagation.'
            ),
            'body_markdown': """## Why Non-Linear Activations Matter

Composing linear layers without an activation collapses into a single linear transformation!
- **ReLU**: `max(0, z)` — fast, avoids vanishing gradients for positive `z`.
- **Sigmoid**: `1 / (1 + exp(-z))` — squashes a real score into `(0, 1)` probability.
- **Softmax**: turns raw logits `[z_1..z_K]` into a probability distribution summing to `1`:
  Subtract `max(z)` first for numerical stability (`exp(z_i - max_z) / sum(...)`) so `exp()` never overflows!

## Gradient Descent Update Rule

To minimize differentiable loss `L(w)` with learning rate `lr`:

`w_new = w_old - lr * dL/dw`

> [!TIP]
> If `lr` is too large, updates overshoot the minimum and diverge; if too small, training crawls.
""",
            'complexity': [
                {'op': 'Single neuron forward pass (D features)', 'time': 'O(D)', 'space': 'O(1)'},
                {'op': 'Stable Softmax + Cross-Entropy (K classes)', 'time': 'O(K)', 'space': 'O(K)'},
                {'op': 'Gradient descent (T steps)', 'time': 'O(T)', 'space': 'O(1)'},
            ],
            'code_examples': {
                'Python': 'import math\n\ndef softmax(logits):\n    m = max(logits)\n    exps = [math.exp(z - m) for z in logits]\n    s = sum(exps)\n    return [e / s for e in exps]\n',
                'C++': 'vector<double> softmax(const vector<double>& z) {\n    double m = *max_element(z.begin(), z.end()), s = 0;\n    vector<double> out(z.size());\n    for (size_t i = 0; i < z.size(); ++i) { out[i] = exp(z[i] - m); s += out[i]; }\n    for (double& v : out) v /= s;\n    return out;\n}\n',
                'Java': 'static double[] softmax(double[] z) {\n    double m = z[0], s = 0;\n    for (double v : z) m = Math.max(m, v);\n    double[] out = new double[z.length];\n    for (int i = 0; i < z.length; i++) { out[i] = Math.exp(z[i] - m); s += out[i]; }\n    for (int i = 0; i < z.length; i++) out[i] /= s;\n    return out;\n}\n',
                'JavaScript': 'function softmax(z) {\n  const m = Math.max(...z);\n  const exps = z.map(v => Math.exp(v - m));\n  const s = exps.reduce((a, b) => a + b, 0);\n  return exps.map(e => e / s);\n}\n',
            },
            'key_takeaways': [
                'Without non-linear activations, deep networks have no more expressive power than linear regression.',
                'Always subtract max(logits) before exp() in softmax for numerical stability.',
                'Subtract lr * gradient to step downhill along the loss surface.',
            ],
        },
        'quiz': [
            ('Why do we subtract max(logits) from each logit before calling exp() in Softmax?',
             ['To change the predicted class', 'To prevent floating-point overflow while keeping probabilities mathematically identical', 'To speed up sorting', 'To make all outputs negative'], 'b',
             'Factoring out exp(m) from numerator and denominator cancels out mathematically while bounding exponents <= 0.'),
            ('What happens to a multi-layer neural network if every activation function is removed (identity only)?',
             ['It learns XOR immediately', 'It collapses into a single linear transformation', 'It avoids overfitting completely', 'Gradients become binary'], 'b',
             'A composition of linear matrix multiplications is still just a single linear transformation.'),
            ('In gradient descent `w = w - lr * grad`, what happens if the learning rate `lr` is set far too high?',
             ['Training stops at 0', 'Updates overshoot the minimum and loss can oscillate or diverge', 'Memory usage doubles', 'Activation turns linear'], 'b',
             'Oversized steps jump past the valley walls, increasing loss instead of descending.'),
        ],
    },
]
