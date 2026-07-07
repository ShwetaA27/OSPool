//this is part of the simulation setup for HTC. Complete code is not included but I have included 
//how the arguments are read in from run.sh and parameters.csv file

int main(int argc, char *argv[]) {
	// Define and print input parameters
	char *scenario = argv[1];
	long seed = atol(argv[2]);
	int PHASE = atoi(argv[3]);
	double mu = atof(argv[4]);
	double plab = atof(argv[5]);
	double plac = atof(argv[6]);
	double rec2new = atof(argv[7]);
	double rec2 = atof(argv[8]);
	long Np0 = atol(argv[9]);
	long REPS2 = atol(argv[10]);
	double rec1 = atof(argv[11]);
	double x = atof(argv[12]); 

	long input_seedvalue = seed;  // Saves a copy of input seed values before seed mutates

long TIME;  double REC, C, swc, sel, abst, bdt, bat, ct;

FILE * inp, * out2;        out2 = fopen("output", "w");      inp = fopen("trajectory", "r");

////////////////////////// paramethers ///////////////////////////////////////////////////
//Constants for plac_plab simulation run
//Np0 = 1000;             	// population size ///// for code testing and quick checks 1K is enough, but for research results go w 10K
TIME =  110*Np0;                // simulation time -- rate recorded over 10N gens follwoing burnin and at burin to confirm eqilibrium
//REPS2 = 1000;                	// number replicate simulation runs
mu =  mu/(double)Np0;       	// mutation rate = numerator mutants per generation
//rec1 = 0.01;                  	// recombiantion rate between rec modifier and sequence

//Variables to be read in from parameters.csv file
//PHASE = rate of change of environment
//rec2 = ancesteral rec rate
//rec2new = invater rec rate
//plab = relative the effect of plasticity 
//plac = relative cost of plasticity
//x = variable amplifying st for plastic haplotypes
