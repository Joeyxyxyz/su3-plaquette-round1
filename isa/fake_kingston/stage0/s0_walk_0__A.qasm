OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $117;
barrier $117, $105, $104;
fin[0] = measure $117;
fin[1] = measure $105;
rec[0] = measure $104;
