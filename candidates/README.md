# candidates/

`retrained_model.joblib` is a retrained QCare model from a pipeline change that silently dropped
`length_of_stay`. It accepts the same 23 inputs and returns the same kind of answers, so every
code test passes, but it catches 137 of the 180 readmissions instead of 148
(recall 0.761 vs the production 0.822). Milestone 4 uses it to show the gate refusing a model
whose code is perfect.
