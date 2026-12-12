OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
bit[1] rec;
x $111;
barrier $98, $111, $112;
fin[0] = measure $98;
fin[1] = measure $111;
rec[0] = measure $112;
