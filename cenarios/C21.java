import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

public class C21 {
    static final class Produto {
        final String codigo;
        final int minimo;
        Produto(String codigo, int minimo) {
            if (codigo.isBlank() || minimo < 0) throw new IllegalArgumentException();
            this.codigo = codigo;
            this.minimo = minimo;
        }
    }
    static final class Estoque {
        private final Map<String, Integer> saldos = new LinkedHashMap<>();
        void entrada(String codigo, int quantidade) {
            if (quantidade <= 0) throw new IllegalArgumentException();
            saldos.merge(codigo, quantidade, Math::addExact);
        }
        boolean retirar(String codigo, int quantidade) {
            if (quantidade <= 0) throw new IllegalArgumentException();
            int saldo = saldos.getOrDefault(codigo, 0);
            if (saldo < quantidade) return false;
            saldos.put(codigo, saldo - quantidade);
            return true;
        }
        int saldo(String codigo) {
            return saldos.getOrDefault(codigo, 0);
        }
        void imprimirBaixos(List<Produto> produtos) {
            for (Produto produto : produtos) {
                if (saldo(produto.codigo) < produto.minimo)
                    System.out.println(produto.codigo + ": " + saldo(produto.codigo));
            }
        }
    }
    public static void main(String[] args) {
        Estoque estoque = new Estoque();
        estoque.entrada("P1", 5);
        System.out.println(estoque.retirar("P1", 3));
        System.out.println(estoque.retirar("P1", 4));
        estoque.imprimirBaixos(List.of(new Produto("P1", 3), new Produto("P2", 1)));
    }
}
