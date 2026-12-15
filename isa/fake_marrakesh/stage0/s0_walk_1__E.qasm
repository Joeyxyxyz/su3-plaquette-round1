OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $46;
barrier $47, $46, $45;
fin[0] = measure $47;
fin[1] = measure $46;
rec[0] = measure $45;
