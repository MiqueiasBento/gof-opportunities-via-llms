import java.util.ArrayList;
import java.util.List;

public class C19 {
    static final class Produto {
        final String nome;
        final int quantidade;
        Produto(String nome, int quantidade) {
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

    static final class Inventario {
        private final List<Produto> entradas = new ArrayList<>();
        void adicionar(Produto entrada) {
            if (entrada == null) throw new IllegalArgumentException("Ausente");
            entradas.add(entrada);
        }
        int total() {
            int soma = 0;
            for (Produto entrada : entradas) soma += entrada.quantidade;
            return soma;
        }
        int quantidadeDeEntradas() {
            return entradas.size();
        }
        String relatorio() {
            StringBuilder texto = new StringBuilder("inventário\n");
            for (Produto entrada : entradas) {
                texto.append(entrada.descrever()).append('\n');
            }
            return texto.append("Total: ").append(total()).toString();
        }
    }

    public static void main(String[] args) {
        Inventario relatorio = new Inventario();
        relatorio.adicionar(new Produto("A", 2));
        relatorio.adicionar(new Produto("B", 3));
        System.out.println(relatorio.relatorio());
        System.out.println(relatorio.quantidadeDeEntradas());
    }
}
