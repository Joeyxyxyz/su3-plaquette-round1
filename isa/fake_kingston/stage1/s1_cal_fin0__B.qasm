OPENQASM 3.0;
include "stdgates.inc";
bit[2] fin;
barrier $90, $89;
fin[0] = measure $90;
fin[1] = measure $89;
