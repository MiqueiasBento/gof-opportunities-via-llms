import java.util.ArrayList;
import java.util.List;

public class C23 {
    static final class Lote {
        final String nome;
        final int quantidade;
        Lote(String nome, int quantidade) {
            if (nome == null || nome.isBlank() || quantidade < 0) {
                throw new IllegalArgumentException("Dados inválidos");
            }
            this.nome = nome;
            this.quantidade = quantidade;
        }
        String descrever() {
            return nome + ": " + quantidade;
        }
    }

    static final class Controle {
        private final List<Lote> entradas = new ArrayList<>();
        void adicionar(Lote entrada) {
            if (entrada == null) throw new IllegalArgumentException("Ausente");
            entradas.add(entrada);
        }
        int total() {
            int soma = 0;
            for (Lote entrada : entradas) soma += entrada.quantidade;
            return soma;
        }
        int quantidadeDeEntradas() {
            return entradas.size();
        }
        String relatorio() {
            StringBuilder texto = new StringBuilder("lotes\n");
            for (Lote entrada : entradas) {
                texto.append(entrada.descrever()).append('\n');
            }
            return texto.append("Total: ").append(total()).toString();
        }
    }

    public static void main(String[] args) {
        Controle relatorio = new Controle();
        relatorio.adicionar(new Lote("A", 2));
        relatorio.adicionar(new Lote("B", 3));
        System.out.println(relatorio.relatorio());
        System.out.println(relatorio.quantidadeDeEntradas());
    }
}
