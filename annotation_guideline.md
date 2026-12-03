# Human Annotation Guideline for Student Pseudocode

## 1. Purpose

This guideline standardizes human evaluation of student pseudocode for programming problems. The purpose is to assess the quality of the algorithmic plan before students implement it as source code.

Evaluate the pseudocode against the **problem statement** and the **approved, problem-specific criteria**. Judge what the student actually wrote. Do not assume that an omitted operation, condition, or case is present.

The evaluation has three independent dimensions:

1. **Correctness** — whether the logic explicitly described in the pseudocode is correct.
2. **Completeness** — whether the pseudocode includes the essential operations, conditions, cases, and outputs required by the problem.
3. **Clarity** — whether a reader can understand the described algorithm from the problem statement and pseudocode.

Correctness and Completeness use a four-level scale. Clarity uses a binary scale.

---

## 2. General Annotation Principles

Apply these principles to every submission:

- Read the problem statement and the approved criteria before evaluating the pseudocode.
- Treat the problem statement and approved criteria as the grading reference. Use the criteria to identify problem-specific requirements; use the problem statement to interpret them.
- Evaluate the student's pseudocode, not an imagined or ideal solution.
- Do not assume that a missing step, branch, operation, or output is present.
- Do not penalize the same issue in multiple dimensions. Classify it according to the type of problem:
  - A required operation or case that is absent is a **Completeness** issue.
  - An operation or condition that is described but logically wrong is a **Correctness** issue.
  - Wording that makes a described operation difficult to understand is a **Clarity** issue.
- Keep the dimensions independent. Pseudocode can be correct but incomplete, incorrect but clear, or complete but incorrect.
- Judge the importance and impact of an issue, not simply the number of issues or the length of the pseudocode.
- Accept reasonable pseudocode shorthand. Do not require source-code syntax, implementation-level detail, or a particular writing style unless the problem or approved criteria explicitly require it.

## 3. Correctness

### 3.1 Definition

Correctness measures whether the algorithmic logic that the student **actually describes** follows the problem requirements and approved criteria.

Evaluate the correctness of described operations, calculations, conditions, decisions, state changes, and ordering. Do not lower Correctness merely because a required operation, condition, case, or output is missing. Missing requirements are assessed under Completeness.

### 3.2 What to evaluate

Check whether each described operation or decision:

- Uses the appropriate logic and calculation.
- Applies the correct conditions and comparisons.
- Updates or uses values consistently with the described algorithm.
- Follows the required sequence when the sequence affects the result.
- Produces the intended behavior for the cases it claims to handle.
- Respects explicit input types, constraints, and requirements when the pseudocode describes how they are handled.

Read the pseudocode as written. Do not infer an `else`, repeated execution, an overwrite, duplicate output, or other control-flow behavior unless the student states or clearly implies it.

Equivalent notation and harmless variable naming differences are acceptable when the intended operation is unambiguous.

### 3.3 What not to evaluate under Correctness

Do **not** lower Correctness because:

- A required operation or calculation is completely absent.
- A required branch, edge case, or output is not mentioned.
- The pseudocode is difficult to understand solely because of unclear wording.
- The student does not provide source-code-level details that are unnecessary for a pseudocode plan.

For example, if the problem requires handling `N = 0` and the student never mentions that case, assess the omission under Completeness. If the student explicitly describes an `N = 0` condition but uses the wrong comparison, assess that described logic under Correctness.

### 3.4 Correctness rating scale

| Rating | Score | Definition |
|---|---:|---|
| **Excellent** | 4 | All described logic is correct. No meaningful logical errors are identified. The pseudocode may still have omissions, which are assessed under Completeness. |
| **Good** | 3 | The main described logic is correct, with only a minor or limited error that affects a narrow detail or case without undermining the overall approach. |
| **Fair** | 2 | One or more significant errors affect an important operation, calculation, condition, or decision, although substantial parts of the described approach remain correct. |
| **Poor** | 1 | The fundamental algorithm or a central operation is incorrect, or multiple major errors prevent the described approach from meaningfully solving the problem. |

### 3.5 Severity guidance

When choosing a rating:

- Consider how important the affected requirement is to the problem's intended result.
- Consider how broadly the error affects valid inputs: a rare boundary case, a limited branch, a common result, or the central goal.
- Consider whether other described logic still achieves important required behavior.
- Do not automatically assign Good just because the general approach is recognizable or some outputs remain correct.
- Do not automatically assign Poor because an error exists. A limited error may warrant Good, while an important error may warrant Fair.
- Do not count one underlying error multiple times merely because it affects several downstream values.
- A central calculation or decision that is fundamentally wrong can warrant Poor even when peripheral steps are correct.

Use the approved problem-specific criteria, including any explicit point weights or score bands, when they are provided. Do not invent numeric weights or a fixed number of errors for each rating.

---

## 4. Completeness

### 4.1 Definition

Completeness measures whether the pseudocode includes the essential algorithmic steps, operations, conditions, cases, and outputs required to address the problem.

Judge whether required elements are **present and meaningfully identified**, not whether their logic is correct. An included but incorrect operation is assessed under Correctness, not treated as absent.

### 4.2 Build a problem-specific checklist

Before assigning a Completeness rating, identify the essential requirements from the problem statement and approved criteria. Depending on the task, the checklist may include:

- Required inputs and input handling.
- Necessary initialization.
- Essential calculations and operations.
- Required conditions and branches.
- Loops or repeated processing when required.
- Relevant boundary and edge cases.
- Required updates or intermediate steps.
- Required outputs and their content.
- Termination or stopping conditions.

Only include requirements supported by the problem statement or approved criteria. Do not add implementation details that are unnecessary for the pseudocode.

### 4.3 What counts as present or missing

- A required operation is **present** when the pseudocode identifies that operation meaningfully, even if its formula, value, or condition is incorrect. Evaluate the error under Correctness.
- A required operation is **missing** when the pseudocode does not describe it.
- A required sub-operation can be missing even when a related or partial calculation is present, if the task requires that sub-operation as an essential part of the operation.
- A required output is present when the pseudocode describes an output action. If the output action is present but specifies the wrong value or variable, assess that error under Correctness. If the required output action is absent, assess it under Completeness.
- A missing edge-case path is a Completeness issue. An explicitly described but incorrect edge-case condition is a Correctness issue.

**Example — vector magnitude:** If the task requires the magnitude of a vector and the pseudocode only sums the squared components, the required square-root sub-operation is missing from the described calculation. Assess the missing sub-operation under Completeness. If the pseudocode explicitly describes a square-root calculation but uses an incorrect formula, assess the formula under Correctness.

### 4.4 What not to evaluate under Completeness

Do **not** lower Completeness merely because:

- An included operation uses an incorrect formula or value.
- An included condition has the wrong comparison or logic.
- An included operation is in the wrong order; assess the logical effect of ordering under Correctness.
- The wording is difficult to understand; assess that under Clarity.

Do not treat every incorrect operation as absent. Do not penalize the same issue as both an omission and an incorrect implementation.

### 4.5 Completeness rating scale

| Rating | Score | Definition |
|---|---:|---|
| **Excellent** | 4 | All essential steps and requirements are included. No important omissions are identified. |
| **Good** | 3 | The main steps are included, with only a minor detail or limited requirement omitted. The omission does not substantially undermine the overall solution. |
| **Fair** | 2 | One or more important steps, operations, conditions, or required cases are omitted, leaving a meaningful part of the problem inadequately addressed. |
| **Poor** | 1 | Several essential parts are omitted, or the pseudocode is too incomplete to adequately address the intended problem. |

### 4.6 Severity guidance

When choosing a rating:

- Consider the importance of each missing requirement to the problem's intended behavior.
- Distinguish a minor missing detail from an essential operation or important case.
- Distinguish a partially described requirement from a completely absent requirement.
- Consider how much of the problem remains addressed by the included steps.
- Group omissions that arise from the same underlying missing operation or path. Do not count several consequences of one omission as separate omissions.
- Do not assign a lower rating solely because several small details are absent if their combined impact remains limited.
- Do not assign Good when an essential operation or important required case is missing and a meaningful part of the problem is therefore unaddressed.

Use the problem-specific checklist and approved criteria as the basis for deciding what is essential. Do not invent a fixed number of omissions for each rating.

---

## 5. Clarity

### 5.1 Definition

Clarity measures whether a reader can understand the algorithmic steps that the student has written, using the problem statement as context.

Clarity is about understandability, not correctness or completeness. Pseudocode is a planning-stage description, so it does not need to use source-code syntax or specify every implementation detail.

### 5.2 Clarity rating scale

| Rating | Definition |
|---|---|
| **Clear** | A reader can follow the main ideas and understand the described operations, conditions, and relationships between steps. Minor wording imperfections, standard shorthand, and reasonable interpretation are acceptable. |
| **Unclear** | Wording, references, or relationships between written steps make an important described operation difficult to understand or open to materially different interpretations. |

### 5.3 When to mark Clear

Mark the pseudocode **Clear** when:

- The main algorithm can be followed.
- The intended action of each important described step can be understood.
- References to values, variables, or previous steps are understandable from context.
- The problem statement supplies context needed to interpret a concise description.
- Minor wording issues do not prevent the reader from understanding the algorithm.

Do not require exact formula restatement, explicit variable declarations, or exhaustive descriptions of every branch and edge case unless the task specifically requires them.

### 5.4 When to mark Unclear

Mark the pseudocode **Unclear** only when an important described operation or decision cannot be understood reliably because of its wording or relationships with other steps.

Examples include:

- A vague instruction that could mean substantially different operations.
- An important variable or reference whose meaning cannot be determined from the problem and pseudocode.
- A description that does not make clear how an important step relates to the preceding or following steps.
- An important operation for which the reader would have to invent an assumption to determine what the student intends.

Before assigning Unclear, identify the specific wording, reference, or relationship that causes the ambiguity.

### 5.5 What not to penalize under Clarity

Do **not** mark pseudocode Unclear merely because:

- Its logic is incorrect.
- A required operation, condition, case, or output is missing.
- It is concise or uses ordinary pseudocode shorthand.
- It does not provide implementation-level details.
- A formula is wrong but can still be understood.
- The reader can understand the described steps with minor interpretation using the problem statement.

A clearly understandable but incorrect step is **Clear**. An incomplete but understandable submission can also be **Clear**.

---

## 6. Distinguishing the Three Dimensions

Use the following decision rules to classify issues consistently.

| What is observed in the pseudocode? | Dimension | How to judge it |
|---|---|---|
| A required operation is not described at all. | Completeness | Identify the missing requirement and assess its importance. |
| An operation is described, but its calculation or logic is wrong. | Correctness | Assess the impact of the incorrect described logic. |
| A required edge case is not mentioned. | Completeness | Assess the importance of the missing case. |
| An edge-case condition is described but uses the wrong comparison. | Correctness | Assess the behavior of the stated condition. |
| An output action is absent. | Completeness | Assess the missing required output. |
| An output action is described but uses the wrong value. | Correctness | Assess the incorrect output behavior. |
| A described step is too vague to determine what operation is intended. | Clarity | Identify the specific ambiguity. |
| A step is understandable but logically incorrect. | Correctness | Do not lower Clarity solely because it is wrong. |
| The pseudocode is understandable but omits important steps. | Completeness | Do not lower Clarity solely because it is incomplete. |
| An operation is described in the wrong order and this changes the algorithm's behavior. | Correctness | Assess the effect of the ordering on the result. |

### Quick decision procedure

For each potential issue, ask:

1. **Is the required operation or behavior described?**
   - No → Completeness.
   - Yes → Continue.
2. **Can the described operation be understood?**
   - No, because of material ambiguity → Clarity.
   - Yes → Continue.
3. **Does the described operation follow the problem requirements?**
   - No → Correctness.
   - Yes → No issue for that operation under these dimensions.

An issue may affect more than one dimension only when there are genuinely separate problems. For example, a submission may omit one required operation (Completeness) and also describe another operation ambiguously (Clarity). Do not duplicate one issue across dimensions.

---

## 7. Annotation Procedure

Follow the same procedure for every submission:

1. **Read the problem statement.** Identify the required behavior, constraints, inputs, and outputs.
2. **Read the approved criteria.** Identify the problem-specific requirements and any explicit scoring weights or distinctions.
3. **Read the entire pseudocode.** Understand its overall approach before assigning any rating.
4. **Evaluate Correctness.** Inspect the operations and decisions that are actually described. Identify incorrect logic and assess its impact. Do not penalize missing steps here.
5. **Evaluate Completeness.** Compare the described steps with the essential-requirement checklist. Identify missing operations, conditions, cases, and outputs.
6. **Evaluate Clarity.** Decide whether the written steps can be understood from the problem statement and pseudocode. Use Unclear only for material ambiguity in an important described operation.
7. **Review dimension separation.** Check that an omission was not also counted as an incorrect operation, and that an understandable error was not also penalized as unclear.
8. **Record concise evidence.** For each non-top rating, identify the specific incorrect logic, omission, or ambiguity that justifies the rating.

---
