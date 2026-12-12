# VOLT 0.3 core language features.
fn double(value)
    return value * 2
end

let ready = true
let numbers = [1, 2, 3]

if ready and 2 < 3
    say double(6)
    say numbers
else
    say "Not ready"
end
