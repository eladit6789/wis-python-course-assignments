from pathlib import Path


def normalize_sequence(sequence):
    """Accept whitespace and an optional single FASTA header."""
    sequence_lines = []
    header_seen = False
    for line in sequence.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith(">"):
            if header_seen or sequence_lines:
                raise ValueError("Enter only one FASTA record, with its header first.")
            header_seen = True
        else:
            sequence_lines.append(line)
    sequence = "".join("".join(sequence_lines).split()).upper()
    if not sequence:
        raise ValueError("The DNA sequence cannot be empty.")

    invalid_bases = set(sequence) - {"A", "C", "G", "T"}
    if invalid_bases:
        raise ValueError(
            f"Invalid DNA characters: {', '.join(sorted(invalid_bases))}"
        )
    return sequence


def calculate_percentages(sequence):
    """Calculate the percentage of each DNA base and of CG/AT bases."""
    sequence = normalize_sequence(sequence)

    sequence_length = len(sequence)
    percentages = {
        base: sequence.count(base) / sequence_length * 100
        for base in "ACGT"
    }
    percentages["CG"] = percentages["C"] + percentages["G"]
    percentages["AT"] = percentages["A"] + percentages["T"]
    return percentages


def main():
    data_file = Path(__file__).with_name("sample_dna.txt")

    try:
        sequence = data_file.read_text(encoding="utf-8")
        percentages = calculate_percentages(sequence)
    except (OSError, ValueError) as error:
        raise SystemExit(f"Error: {error}") from error

    print(f"DNA sequence: {normalize_sequence(sequence)}")
    print("Nucleotide percentages:")
    for base in "ACGT":
        print(f"{base}: {percentages[base]:.2f}%")
    print(f"CG: {percentages['CG']:.2f}%")
    print(f"AT: {percentages['AT']:.2f}%")


if __name__ == "__main__":
    main()
