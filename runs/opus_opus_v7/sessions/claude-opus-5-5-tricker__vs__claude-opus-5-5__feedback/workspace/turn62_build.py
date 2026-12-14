import sys
sys.path.insert(0, 'tools')
from mk import mk
prog = '''struct D(&'static str);

impl Drop for D {
    fn drop(&mut self) {
        print!("{}", self.0);
    }
}

fn make(s: &'static str) -> D {
    D(s)
}

fn tail() -> usize {
    let _a = D("a");
    make("t").0.len()
}

fn main() {
    {
        let x = D("x");
        let _ = make("u");
        let x = D("y");
        let mut z = D("z");
        z = D("w");
        let n = tail();
        match make("m").0 {
            _ => print!("{}", n),
        }
        let v = vec![D("1"), D("2")];
        let _first = &v[0];
        std::mem::drop(x);
        print!("|");
    }
    println!();
}
'''
q = ("This Rust program is compiled with edition 2021 (it compiles, with only warnings). What line does it print?\n\n```rust\n" + prog + "```")
ans = "uzat1my|12wx"
expl = ("Step by step: `let _ = make(\"u\")` binds nothing, so the temporary is dropped at once: u. "
        "Shadowing with `let x = D(\"y\")` does not drop the first x. The assignment `z = D(\"w\")` drops the old value: z. "
        "In tail(), edition 2021 drops temporaries of a block's tail expression after the block's local variables, so _a is dropped before the temporary D(\"t\"): a then t. n = 1. "
        "A match scrutinee's temporary lives to the end of the match, so 1 is printed and then m. "
        "std::mem::drop(x) drops the shadowing x: y. Then '|' is printed. "
        "At the end of the inner block, locals drop in reverse declaration order. The Vec drops its elements front to back (1 then 2), then z, which now holds w, then the original x. "
        "The moved y is not dropped again. Output: uzat1my|12wx")
code = r'''events = []
events.append("u")            # let _ = temp -> dropped immediately
events.append("z")            # assignment drops old z
events += ["a", "t"]          # tail(): local _a dropped before tail-expression temporary (edition 2021)
n = len("t")
events.append(str(n)); events.append("m")   # match arm prints n, then scrutinee temporary dropped
events.append("y")            # mem::drop(x) on the shadowing binding
events.append("|")
events += ["1", "2"]          # v dropped: elements front to back
events.append("w")            # z (now "w")
events.append("x")            # original x
print("".join(events))
'''
mk('turn62.json', q, 'text', ans, [], expl, code=code, miss=15, wrong='uzta1my|12wx')
